// mindtwin engine: one set of weights, several minds.
//   active twin : generates; the residual stream after each watched layer is read as words (logit lens)
//   dormant twin: idle until poked; then rewound to a chosen token, its state is edited at one layer,
//                 and the difference to an unedited run of the same token is reported
//   blank twin  : has only seen an empty conversation; the active mind's state is copied into it (mirror)
// JSON lines on stdin (commands) and stdout (events).
#include "llama.h"
#include "ggml.h"
#include "ggml-backend.h"
#include "ggml-cpu.h"
#include "gguf.h"
#include <nlohmann/json.hpp>
#include <algorithm>
#include <clocale>
#include <cctype>
#include <cmath>
#include <condition_variable>
#include <cstdio>
#include <cstring>
#include <deque>
#include <iostream>
#include <map>
#include <mutex>
#include <random>
#include <string>
#include <thread>
#include <vector>
using json = nlohmann::ordered_json;
using vec = std::vector<float>;

static void emit(const json & j) {
    std::string s = j.dump(-1, ' ', false, json::error_handler_t::replace);
    s += '\n';
    fwrite(s.data(), 1, s.size(), stdout);
    fflush(stdout);
}
[[noreturn]] static void die(const std::string & m) { emit({{"ev", "fatal"}, {"msg", m}}); exit(1); }

// ---------------------------------------------------------------- hooks into the graph

struct Hook {
    std::map<int, vec> h;          // layer -> residual stream of the newest token
    int   poke_layer = -1;         // edit this layer's output in place
    vec   dir;                     // unit direction
    bool  replace = false;         // mirror: overwrite the whole state with dir
    bool  remove = true;           // remove: project dir out. otherwise: add delta * dir
    float delta = 0;               // amount to add, or (after a removal) the size of what was removed
    bool  applied = false;
    std::vector<vec> erase;        // testbed: project these (orthonormal) out of every token, layers erase_lo..erase_hi
    int   erase_lo = 0, erase_hi = -1;
    int   erased = 0;              // rows edited, so the caller can prove the edit happened
    bool  keep_rows = false;       // testbed: keep every token's state, not just the newest
    std::map<int, vec> rows;
};

static bool on_tensor(ggml_tensor * t, bool ask, void * ud) {
    if (strncmp(t->name, "l_out-", 6) != 0) return !ask;
    if (ask) return true;
    auto & k = *(Hook *) ud;
    const int il = atoi(t->name + 6);
    const size_t n = t->ne[0], off = (size_t)(t->ne[1] - 1) * t->nb[1];
    if (t->type != GGML_TYPE_F32) return true;
    if ((!k.erase.empty() && il >= k.erase_lo && il <= k.erase_hi) || k.keep_rows) {
        const size_t rows = t->ne[1];
        vec all(n * rows);
        for (size_t j = 0; j < rows; j++) ggml_backend_tensor_get(t, all.data() + j * n, j * t->nb[1], n * sizeof(float));
        if (!k.erase.empty() && il >= k.erase_lo && il <= k.erase_hi) {
            for (size_t j = 0; j < rows; j++) for (const vec & d : k.erase) {
                float * x = all.data() + j * n;
                double dot = 0;
                for (size_t i = 0; i < n; i++) dot += (double) x[i] * d[i];
                for (size_t i = 0; i < n; i++) x[i] -= (float) dot * d[i];
            }
            for (size_t j = 0; j < rows; j++) ggml_backend_tensor_set(t, all.data() + j * n, j * t->nb[1], n * sizeof(float));
            k.erased += (int) rows;
        }
        if (k.keep_rows) { vec & o = k.rows[il]; o.insert(o.end(), all.begin(), all.end()); }
    }
    vec & v = k.h[il];
    v.resize(n);
    ggml_backend_tensor_get(t, v.data(), off, n * sizeof(float));
    if (il == k.poke_layer && k.dir.size() == n) {
        if (k.replace) v = k.dir;
        else if (k.remove) {
            double dot = 0;
            for (size_t i = 0; i < n; i++) dot += (double) v[i] * k.dir[i];
            k.delta = (float) -dot;
        }
        if (!k.replace) for (size_t i = 0; i < n; i++) v[i] += k.delta * k.dir[i];
        ggml_backend_tensor_set(t, v.data(), off, n * sizeof(float));
        k.applied = true;
    }
    return true;
}

// ---------------------------------------------------------------- the lens: final norm + unembedding

struct Top { int id; float p; };
struct Reading { std::vector<Top> top; float entropy; };

struct Lens {
    ggml_context * wctx = nullptr;
    ggml_tensor  * norm = nullptr, * out = nullptr;
    std::vector<uint8_t> buf;
    float eps = 1e-5f;
    int n_embd = 0, n_vocab = 0, threads = 4;
    std::string arch;

    void load(const std::string & path) {
        gguf_init_params ip = { true, &wctx };
        gguf_context * g = gguf_init_from_file(path.c_str(), ip);
        if (!g) die("cannot read the model file");
        int k = gguf_find_key(g, "general.architecture");
        arch = k < 0 ? "" : gguf_get_val_str(g, k);
        k = gguf_find_key(g, (arch + ".attention.layer_norm_rms_epsilon").c_str());
        if (k < 0) die("this model's architecture (" + arch + ") is not supported: no RMS norm");
        eps  = gguf_get_val_f32(g, k);
        norm = ggml_get_tensor(wctx, "output_norm.weight");
        out  = ggml_get_tensor(wctx, "output.weight");
        if (!out) out = ggml_get_tensor(wctx, "token_embd.weight");      // tied embeddings
        if (!norm || !out) die("the model file has no output norm or unembedding");
        n_embd = (int) out->ne[0]; n_vocab = (int) out->ne[1];
        const size_t a = ggml_nbytes(norm), pad = GGML_PAD(a, 64);
        buf.resize(pad + ggml_nbytes(out) + 64);
        uint8_t * base = (uint8_t *) GGML_PAD((uintptr_t) buf.data(), 64);
        FILE * f = fopen(path.c_str(), "rb");
        for (auto [t, dst] : { std::pair<ggml_tensor *, uint8_t *>{norm, base}, {out, base + pad} }) {
            const size_t off = gguf_get_data_offset(g) + gguf_get_tensor_offset(g, gguf_find_tensor(g, t->name));
            if (!f || fseeko(f, (off_t) off, SEEK_SET) || fread(dst, 1, ggml_nbytes(t), f) != ggml_nbytes(t))
                die("could not read the unembedding (split or incomplete model file?)");
            t->data = dst;
        }
        fclose(f);
        gguf_free(g);
        if (norm->type != GGML_TYPE_F32) die("unexpected norm type");
    }

    // hidden states -> logits, one row per state
    std::vector<float> logits(const std::vector<const vec *> & hs) const {
        const int L = (int) hs.size();
        const size_t mem = (size_t) L * (n_embd * 3 + n_vocab) * sizeof(float) + (64u << 20);
        ggml_context * c = ggml_init({ mem, nullptr, false });
        ggml_tensor * x = ggml_new_tensor_2d(c, GGML_TYPE_F32, n_embd, L);
        for (int i = 0; i < L; i++) memcpy((float *) x->data + (size_t) i * n_embd, hs[i]->data(), n_embd * sizeof(float));
        ggml_tensor * y = ggml_mul_mat(c, out, ggml_mul(c, ggml_rms_norm(c, x, eps), norm));
        ggml_cgraph * gf = ggml_new_graph(c);
        ggml_build_forward_expand(gf, y);
        if (ggml_graph_compute_with_ctx(c, gf, threads) != GGML_STATUS_SUCCESS) die("lens computation failed");
        std::vector<float> r((float *) y->data, (float *) y->data + (size_t) L * n_vocab);
        ggml_free(c);
        return r;
    }

    // direction in the residual stream that raises this word's logit
    vec direction(int id, bool unit = true) const {
        vec row(n_embd);
        const uint8_t * src = (const uint8_t *) out->data + (size_t) id * out->nb[1];
        if (out->type == GGML_TYPE_F32) memcpy(row.data(), src, n_embd * sizeof(float));
        else ggml_get_type_traits(out->type)->to_float(src, row.data(), n_embd);
        double s = 0;
        for (int i = 0; i < n_embd; i++) { row[i] *= ((float *) norm->data)[i]; s += (double) row[i] * row[i]; }
        if (!unit) return row;
        s = std::sqrt(s) + 1e-30;
        for (auto & v : row) v = (float) (v / s);
        return row;
    }
};

static vec log_softmax(const float * l, int n) {
    float m = *std::max_element(l, l + n);
    double s = 0;
    for (int i = 0; i < n; i++) s += std::exp((double) (l[i] - m));
    const float z = m + (float) std::log(s);
    vec r(n);
    for (int i = 0; i < n; i++) r[i] = l[i] - z;
    return r;
}
static double kl(const vec & a, const vec & b) {        // KL(a || b), in nats
    double s = 0;
    for (size_t i = 0; i < a.size(); i++) s += std::exp((double) a[i]) * ((double) a[i] - b[i]);
    return std::max(0.0, s);
}
static Reading read(const float * l, int n, int k) {
    vec lp = log_softmax(l, n);
    std::vector<int> ix(n);
    for (int i = 0; i < n; i++) ix[i] = i;
    std::partial_sort(ix.begin(), ix.begin() + k, ix.end(), [&](int a, int b) { return lp[a] > lp[b]; });
    Reading r;
    double e = 0;
    for (float v : lp) if (v > -30) e -= std::exp((double) v) * v;
    r.entropy = (float) e;
    for (int i = 0; i < k; i++) r.top.push_back({ ix[i], std::exp(lp[ix[i]]) });
    return r;
}

// ---------------------------------------------------------------- one mind

struct Mind {
    llama_context * ctx = nullptr;
    llama_batch_ext * batch = nullptr;
    Hook hook;
    int n_past = 0, n_batch = 512;

    void init(llama_model * m, int n_ctx, int threads, bool full = true) {
        auto p = llama_context_default_params();
        p.n_ctx = n_ctx; p.n_batch = n_batch; p.n_ubatch = n_batch;
        p.n_threads = p.n_threads_batch = threads;
        p.swa_full = full;                                // lets the twin rewind to any token
        p.cb_eval = on_tensor; p.cb_eval_user_data = &hook;
        ctx = llama_init_from_model(m, p);
        if (!ctx) die("not enough memory for a context; try a smaller --ctx");
        batch = llama_batch_ext_init(ctx);
    }
    void feed(const llama_token * t, int n) {
        while (n > 0) {
            const int k = std::min(n, n_batch);
            llama_batch_ext_clear(batch);
            for (int i = 0; i < k; i++) {
                const int ix = llama_batch_ext_add_token(batch, 0, t[i]);
                const llama_pos pos = n_past + i;
                if (ix < 0 || !llama_batch_ext_set_pos(batch, ix, &pos)) die("bad token batch");
            }
            llama_batch_ext_set_output_logits(batch, k - 1, true);
            const int rc = llama_process(ctx, LLAMA_PROCESS_TYPE_DECODE, batch);
            if (rc) die("decode failed (" + std::to_string(rc) + ")");
            n_past += k; t += k; n -= k;
        }
    }
    void rewind(int pos) {
        if (pos >= n_past) return;
        if (!llama_memory_seq_rm(llama_get_memory(ctx), 0, pos, -1)) {
            llama_memory_clear(llama_get_memory(ctx), true);
            pos = 0;
        }
        n_past = pos;
    }
    const float * logits() { return llama_get_logits_ith(ctx, -1); }
};

// ---------------------------------------------------------------- engine

struct Engine {
    llama_model * model = nullptr;
    const llama_vocab * vocab = nullptr;
    Lens lens;
    Mind active, twin, blank;
    std::vector<llama_token> blank_toks, probe_toks;
    int live = -1;                                        // layer mirrored on every token, or -1
    std::vector<int> layers;                              // watched layers, last one always included
    std::vector<llama_token> toks;                        // the whole conversation
    int n_layer = 0, n_ctx = 0;
    std::vector<llama_chat_message> msgs;
    std::deque<std::string> keep;                         // owns message text
    size_t prev_len = 0;

    std::mutex mu; std::condition_variable cv; std::deque<json> inbox; bool eof = false, stop = false;

    std::string piece(int id) const {
        char b[256];
        const int n = llama_token_to_piece(vocab, id, b, sizeof b, 0, true);
        return n > 0 ? std::string(b, n) : "";
    }
    json readings(const std::map<int, vec> & h, std::vector<float> * raw = nullptr) {
        std::vector<const vec *> hs;
        for (int l : layers) {
            auto it = h.find(l);
            if (it == h.end() || (int) it->second.size() != lens.n_embd) die("this model does not expose layer " + std::to_string(l));
            hs.push_back(&it->second);
        }
        std::vector<float> lg = lens.logits(hs);
        std::vector<Reading> rs(layers.size());
        std::vector<std::thread> th;
        for (int w = 0; w < lens.threads; w++) th.emplace_back([&, w] {
            for (size_t i = w; i < layers.size(); i += lens.threads) rs[i] = read(lg.data() + i * lens.n_vocab, lens.n_vocab, 3);
        });
        for (auto & t : th) t.join();
        json a = json::array();
        for (size_t i = 0; i < layers.size(); i++) {
            json tops = json::array();
            for (auto & t : rs[i].top) tops.push_back({ t.id, piece(t.id), std::round(t.p * 1e4) / 1e4 });
            a.push_back({{"l", layers[i]}, {"top", tops}, {"ent", std::round(rs[i].entropy * 100) / 100}});
        }
        if (raw) *raw = std::move(lg);
        return a;
    }

    // The lens applied to the last layer must reproduce the model's own output. If not, every reading is suspect.
    double self_check(Mind & m) {
        const vec a = log_softmax(m.logits(), lens.n_vocab);
        const std::vector<float> l = lens.logits({ &m.hook.h.at(n_layer - 1) });
        return kl(a, log_softmax(l.data(), lens.n_vocab));
    }

    void init_blank() {
        llama_chat_message m[] = { { "user", "." } };
        const char * tm = llama_model_chat_template(model, nullptr);
        std::vector<char> b(4096);
        const int n = llama_chat_apply_template(tm, m, 1, true, b.data(), (int) b.size());
        blank_toks = tokenize(n > 0 && n <= (int) b.size() ? std::string(b.data(), n) : ".\n", true);
        blank.feed(blank_toks.data(), (int) blank_toks.size());
    }
    // Copy one state of the active mind into the blank twin's newest token and see what it would say next.
    vec transplant(int layer, const vec * state) {
        blank.rewind((int) blank_toks.size() - 1);
        if (blank.n_past + 1 < (int) blank_toks.size()) blank.feed(blank_toks.data() + blank.n_past, (int) blank_toks.size() - 1 - blank.n_past);
        blank.hook.poke_layer = state ? layer : -1;
        blank.hook.replace = true; blank.hook.applied = false;
        if (state) blank.hook.dir = *state;
        blank.feed(&blank_toks.back(), 1);
        blank.hook.poke_layer = -1;
        if (state && !blank.hook.applied) die("the mirror did not reach the model");
        return log_softmax(blank.logits(), lens.n_vocab);
    }
    json top_of(const vec & lp) {
        const int i = (int) (std::max_element(lp.begin(), lp.end()) - lp.begin());
        return { i, piece(i), std::exp(lp[i]) };
    }
    void rewind_twin(int pos) {
        if (!probe_toks.empty()) { twin.rewind(0); probe_toks.clear(); }
        twin.hook.poke_layer = -1;
        twin.rewind(pos);
        if (twin.n_past < pos) twin.feed(toks.data() + twin.n_past, pos - twin.n_past);
    }
    // Sweep: at which layer does the active mind's state alone make a stranger say the same thing?
    void mirror(const json & c) {
        const int pos = c.value("pos", -1);
        if (pos < 0 || pos >= (int) toks.size()) { emit({{"ev", "error"}, {"msg", "That token cannot be mirrored."}}); return; }
        rewind_twin(pos);
        twin.feed(&toks[pos], 1);
        const vec want = log_softmax(twin.logits(), lens.n_vocab);
        const std::map<int, vec> h = twin.hook.h;
        const int next = (int) (std::max_element(want.begin(), want.end()) - want.begin());
        const vec cold = transplant(-1, nullptr);
        json rows = json::array();
        int from = -1;
        for (int l : layers) {
            const vec got = transplant(l, &h.at(l));
            const json t = top_of(got);
            const bool same = t[0] == next;
            from = same ? (from < 0 ? l : from) : -1;
            rows.push_back({{"l", l}, {"kl", kl(want, got)}, {"p", std::exp(got[next])}, {"top", t}, {"same", same}});
        }
        emit({{"ev", "mirror"}, {"pos", pos}, {"next", top_of(want)}, {"cold", {{"kl", kl(want, cold)}, {"top", top_of(cold)}, {"p", std::exp(cold[next])}}}, {"rows", rows}, {"from", from}});
    }

    bool next_command(json & j, bool wait) {
        std::unique_lock<std::mutex> lk(mu);
        if (wait) cv.wait(lk, [&] { return eof || !inbox.empty(); });
        if (inbox.empty()) return false;
        j = inbox.front(); inbox.pop_front();
        return true;
    }

    std::vector<llama_token> tokenize(const std::string & s, bool first) {
        const int n = -llama_tokenize(vocab, s.data(), (int) s.size(), nullptr, 0, first, true);
        std::vector<llama_token> t(std::max(n, 0));
        if (n > 0) llama_tokenize(vocab, s.data(), (int) s.size(), t.data(), n, first, true);
        return t;
    }

    void say(const char * role, const std::string & s) { keep.push_back(s); msgs.push_back({ role, keep.back().c_str() }); }
    std::string render(bool add_ass) {
        const char * tm = llama_model_chat_template(model, nullptr);
        std::vector<char> b(1 << 16);
        int n = llama_chat_apply_template(tm, msgs.data(), msgs.size(), add_ass, b.data(), (int) b.size());
        if (n > (int) b.size()) { b.resize(n); n = llama_chat_apply_template(tm, msgs.data(), msgs.size(), add_ass, b.data(), n); }
        if (n < 0) { std::string s; for (auto & m : msgs) s += std::string(m.content) + "\n"; return s; }   // no template
        return std::string(b.data(), n);
    }

    void ask(const std::string & text, int max_new) {
        if (msgs.empty() && lens.arch == "gpt-oss")
            say("system", "You are ChatGPT, a large language model trained by OpenAI.\n\nReasoning: low\n\n"
                          "# Valid channels: analysis, commentary, final. Channel must be included for every message.");
        say("user", text);
        const std::string full = render(true);
        std::vector<llama_token> in = tokenize(full.substr(std::min(prev_len, full.size())), toks.empty());
        if (in.empty()) return;
        if ((int) (toks.size() + in.size()) + 8 > n_ctx) { emit({{"ev", "error"}, {"msg", "The conversation is full. Press New."}}); msgs.pop_back(); return; }
        emit({{"ev", "start"}, {"pos", toks.size() + in.size() - 1}, {"prompt_tokens", in.size()}});
        active.feed(in.data(), (int) in.size());
        toks.insert(toks.end(), in.begin(), in.end());
        const double chk = self_check(active);
        emit({{"ev", "check"}, {"kl", chk}, {"ok", chk < 0.02}});
        std::string reply;
        stop = false;
        std::string why = "length";
        for (int n = 0; n < max_new; n++) {
            // position p: what the model holds after reading token p, i.e. while choosing the next one
            const int p = (int) toks.size() - 1;
            const float * l = active.logits();
            const llama_token id = (llama_token) (std::max_element(l, l + lens.n_vocab) - l);
            const bool end = llama_vocab_is_eog(vocab, id);
            json mir;
            if (live >= 0) {
                const vec got = transplant(live, &active.hook.h.at(live));
                const json t = top_of(got);
                mir = {{"l", live}, {"top", t}, {"p", std::exp(got[id])}, {"same", t[0] == id}};
            }
            emit({{"ev", "tok"}, {"pos", p}, {"id", id}, {"text", piece(id)}, {"end", end}, {"layers", readings(active.hook.h)}, {"mirror", mir}});
            if (end) why = "done";
            else reply += piece(id);
            if ((int) toks.size() + 1 >= n_ctx) { why = "full"; break; }
            active.feed(&id, 1);
            toks.push_back(id);
            json c;
            while (next_command(c, false)) handle(c, true);
            if (end) break;
            if (stop) { why = "stopped"; break; }
        }
        say("assistant", reply);
        prev_len = render(false).size();
        emit({{"ev", "done"}, {"why", why}});
    }

    // Wake the twin at token pos, edit one layer, compare with its own unedited run of the same token.
    void poke(const json & c) {
        const int pos = c.value("pos", -1), layer = c.value("layer", -1), word = c.value("word", -1), run = std::clamp(c.value("run", 12), 0, 64);
        const bool remove = c.value("mode", "remove") != "push";
        const float force = std::clamp(c.value("force", 0.5f), 0.01f, 4.0f);
        if (pos < 0 || pos >= (int) toks.size() || word < 0 || word >= lens.n_vocab || std::find(layers.begin(), layers.end(), layer) == layers.end()) {
            emit({{"ev", "error"}, {"msg", "That spot cannot be poked."}}); return;
        }
        rewind_twin(pos);
        const llama_token t = toks[pos];
        auto visit = [&](int lay, const vec & dir, bool rem, float delta) {
            twin.rewind(pos);
            twin.hook.poke_layer = lay; twin.hook.dir = dir; twin.hook.remove = rem; twin.hook.delta = delta; twin.hook.applied = false;
            twin.feed(&t, 1);
            twin.hook.poke_layer = -1;
            if (lay >= 0 && !twin.hook.applied) die("the poke did not reach the model");
            return log_softmax(twin.logits(), lens.n_vocab);
        };
        // 1. sham: same steps, no edit. This is the baseline.
        const vec base = visit(-1, {}, true, 0);
        const std::map<int, vec> h0 = twin.hook.h;
        const int top0 = (int) (std::max_element(base.begin(), base.end()) - base.begin());
        // 2. the poke
        const vec dir = lens.direction(word);
        double nrm = 0;
        for (float v : h0.at(layer)) nrm += (double) v * v;
        nrm = std::sqrt(nrm);
        const vec hit = visit(layer, dir, remove, (float) (force * nrm));
        const double size = std::fabs(twin.hook.delta);
        const std::map<int, vec> h1 = twin.hook.h;
        const double eff = kl(base, hit);
        const int top1 = (int) (std::max_element(hit.begin(), hit.end()) - hit.begin());
        // 3. controls: nudges of the same size in random directions
        std::mt19937 rng(1234567u + pos * 31u + layer * 7u + word);
        std::normal_distribution<float> gauss;
        json ctrl = json::array();
        double worst = 0;
        for (int k = 0; k < 4; k++) {
            vec r(lens.n_embd);
            double s = 0;
            for (auto & v : r) { v = gauss(rng); s += (double) v * v; }
            for (auto & v : r) v = (float) (v / std::sqrt(s));
            const double e = kl(base, visit(layer, r, false, (float) size));
            ctrl.push_back(e);
            worst = std::max(worst, e);
        }
        // 4. let the twin talk on, once untouched and once poked
        auto ramble = [&](bool poked) {
            vec l = poked ? visit(layer, dir, remove, (float) (force * nrm)) : visit(-1, {}, true, 0);
            std::string s;
            for (int i = 0; i < run && twin.n_past + 1 < n_ctx; i++) {
                const llama_token id = (llama_token) (std::max_element(l.begin(), l.end()) - l.begin());
                if (llama_vocab_is_eog(vocab, id)) break;
                s += piece(id);
                twin.feed(&id, 1);
                l.assign(twin.logits(), twin.logits() + lens.n_vocab);
            }
            return s;
        };
        const std::string s0 = run ? ramble(false) : "", s1 = run ? ramble(true) : "";
        twin.rewind(pos);
        // map: the twin's layers next to the unpoked ones
        std::vector<float> L0, L1;
        readings(h0, &L0);
        json map = readings(h1, &L1);
        for (size_t i = 0; i < layers.size(); i++)
            map[i]["kl"] = kl(log_softmax(L0.data() + i * lens.n_vocab, lens.n_vocab), log_softmax(L1.data() + i * lens.n_vocab, lens.n_vocab));
        const bool matters = eff > 0.01 && eff > 2 * worst;
        emit({{"ev", "poke"}, {"pos", pos}, {"layer", layer}, {"word", word}, {"text", piece(word)}, {"mode", remove ? "remove" : "push"},
              {"effect", eff}, {"controls", ctrl}, {"matters", matters}, {"size", size / (nrm + 1e-30)},
              {"word_p", { std::exp(base[word]), std::exp(hit[word]) }}, {"next", { piece(top0), piece(top1) }}, {"next_id", { top0, top1 }},
              {"next_p", { std::exp(base[top0]), std::exp(hit[top0]) }}, {"says", { s0, s1 }}, {"map", map}, {"tag", c.value("tag", "")}});
    }

    // ---- testbed: one question, forced to answer at once, under a list of edits. Nothing here is shown on the live page.
    std::string probe_prompt(const std::string & q, const std::string & prefill) {
        const char * tm = llama_model_chat_template(model, nullptr);
        const bool oss = lens.arch == "gpt-oss";
        const std::string sys = "You are ChatGPT, a large language model trained by OpenAI.\n\nReasoning: low\n\n"
                                "# Valid channels: analysis, commentary, final. Channel must be included for every message.";
        std::vector<llama_chat_message> m;
        if (oss) m.push_back({ "system", sys.c_str() });
        m.push_back({ "user", q.c_str() });
        std::vector<char> b(1 << 15);
        const int n = llama_chat_apply_template(tm, m.data(), m.size(), true, b.data(), (int) b.size());
        std::string s = n > 0 && n <= (int) b.size() ? std::string(b.data(), n) : q + "\n";
        if (oss) s += "<|channel|>final<|message|>";
        return s + prefill;
    }
    void probe(const json & c) {
        const std::string q = c.at("q"), pre = c.value("prefill", "");
        const std::vector<int> track = c.at("track").get<std::vector<int>>();
        for (int w : track) if (w < 0 || w >= lens.n_vocab) throw std::runtime_error("bad word id");
        const std::string head = c.value("head", ""), tail = c.value("tail", ""), want = c.value("want", "");
        const std::vector<llama_token> t = tokenize(probe_prompt(head + q + tail, pre), true), e = tokenize(probe_prompt(head + tail, pre), true);
        const int n = (int) t.size();
        int p = 0;                                         // first token of the question; edits never touch the preamble
        while (p < n - 1 && p < (int) e.size() && t[p] == e[p]) p++;
        if (n + 8 > n_ctx) throw std::runtime_error("question too long");
        auto lps = [&](const vec & l) { json a = json::array(); for (int w : track) a.push_back(l[w]); return a; };
        Hook & k = twin.hook;
        k.poke_layer = -1; k.erase.clear();
        int same = 0;                                      // reuse the cached preamble
        while (same < p && same < (int) probe_toks.size() && probe_toks[same] == t[same]) same++;
        twin.rewind(same);
        if (twin.n_past < p) twin.feed(t.data() + twin.n_past, p - twin.n_past);
        probe_toks.assign(t.begin(), t.begin() + p);
        // base run
        k.rows.clear(); k.keep_rows = true;
        twin.feed(t.data() + p, n - p);
        k.keep_rows = false;
        const vec base = log_softmax(twin.logits(), lens.n_vocab);
        const std::map<int, vec> h0 = k.h;
        json out = {{"ev", "probe"}, {"rid", c.value("rid", "")}, {"n", n}, {"q_from", p}, {"kl_check", self_check(twin)}, {"top", top_of(base)}, {"lp", lps(base)}};
        if (c.value("read", false)) {                      // each tracked word's strongest lens logit per layer, over the question's tokens
            std::vector<vec> dirs;
            for (int w : track) dirs.push_back(lens.direction(w, false));
            json rd = json::array();
            for (int l : layers) {
                const vec & all = k.rows.at(l);
                json a = json::array();
                for (const vec & d : dirs) {
                    double best = -1e30;
                    for (size_t o = 0; o + lens.n_embd <= all.size(); o += lens.n_embd) {
                        double dot = 0, sq = 0;
                        for (int i = 0; i < lens.n_embd; i++) { dot += (double) all[o + i] * d[i]; sq += (double) all[o + i] * all[o + i]; }
                        best = std::max(best, dot / std::sqrt(sq / lens.n_embd + lens.eps));
                    }
                    a.push_back(std::round(best * 1e4) / 1e4);
                }
                rd.push_back({{"l", l}, {"logit", a}});
            }
            out["read"] = rd;
        }
        k.rows.clear();
        // Let the model write its answer, and keep the exact pieces that spell the wanted word. Edited runs are then
        // scored on how likely they still make those same pieces, so capitals and split words don't matter.
        std::vector<llama_token> seq;
        if (!want.empty()) {
            std::vector<llama_token> g;
            std::string said;
            std::vector<size_t> ends;
            vec l = base;
            for (int i = 0; i < 10; i++) {
                const llama_token id = (llama_token) (std::max_element(l.begin(), l.end()) - l.begin());
                if (llama_vocab_is_eog(vocab, id)) break;
                g.push_back(id); said += piece(id); ends.push_back(said.size());
                twin.feed(&id, 1);
                l.assign(twin.logits(), twin.logits() + lens.n_vocab);
            }
            auto letter = [](unsigned char ch) { return std::isalnum(ch) || ch >= 0x80; };
            size_t a = 0;
            while (a < said.size() && !std::isalnum((unsigned char) said[a])) a++;
            const size_t z = a + want.size();
            bool same = z <= said.size() && (z == said.size() || !letter(said[z]));
            for (size_t i = 0; same && i < want.size(); i++) same = std::tolower((unsigned char) said[a + i]) == std::tolower((unsigned char) want[i]);
            for (size_t i = 0; same && i < g.size(); i++) { seq.push_back(g[i]); if (ends[i] >= z) break; }
            out["said"] = said; out["right"] = same; out["pieces"] = seq.size(); out["first"] = seq.empty() ? -1 : seq[0];
        }
        auto answer_lp = [&](vec l) {                      // continues from the twin's current state
            double s = 0;
            for (size_t i = 0; i < seq.size(); i++) {
                s += l[seq[i]];
                if (i + 1 < seq.size()) { twin.feed(&seq[i], 1); l = log_softmax(twin.logits(), lens.n_vocab); }
            }
            return s;
        };
        if (!seq.empty()) {                                // baseline measured with the same steps as the edited runs
            twin.rewind(p);
            if (twin.n_past < p) twin.feed(t.data() + twin.n_past, p - twin.n_past);
            twin.feed(t.data() + p, n - p);
            out["ans"] = answer_lp(log_softmax(twin.logits(), lens.n_vocab));
        }
        auto last_token = [&](int layer, const vec & dir, bool rem, float delta) {
            twin.rewind(n - 1);
            if (twin.n_past < n - 1) twin.feed(t.data() + twin.n_past, n - 1 - twin.n_past);
            k.poke_layer = layer; k.dir = dir; k.remove = rem; k.delta = delta; k.applied = false;
            twin.feed(&t[n - 1], 1);
            k.poke_layer = -1;
            if (layer >= 0 && !k.applied) die("the poke did not reach the model");
            return log_softmax(twin.logits(), lens.n_vocab);
        };
        json runs = json::array();
        for (const json & u : c.value("runs", json::array())) {
            const std::string kind = u.at("kind");
            if (kind == "sham") {                          // same steps as a poke, no edit
                const vec l = last_token(-1, {}, true, 0);
                runs.push_back({{"kl", kl(base, l)}, {"lp", lps(l)}});
            } else if (kind == "poke") {                   // the live page's Remove button, with its own controls
                const int layer = u.at("layer");
                const vec sham = last_token(-1, {}, true, 0);
                const vec hit = last_token(layer, lens.direction(u.at("word").get<int>()), true, 0);
                const float size = std::fabs(k.delta);
                std::mt19937 rng(u.value("seed", 1u));
                std::normal_distribution<float> gauss;
                json ctl = json::array();
                for (int i = 0; i < 4; i++) {
                    vec d(lens.n_embd); double sq = 0;
                    for (auto & v : d) { v = gauss(rng); sq += (double) v * v; }
                    for (auto & v : d) v = (float) (v / std::sqrt(sq));
                    ctl.push_back(kl(sham, last_token(layer, d, false, size)));
                }
                runs.push_back({{"kl", kl(sham, hit)}, {"controls", ctl}, {"lp", lps(hit)}});
            } else if (kind == "erase") {                  // take a word out of every question token, across a band of layers
                std::vector<vec> basis;
                for (int w : u.at("words").get<std::vector<int>>()) {
                    vec d = lens.direction(w);
                    for (const vec & b : basis) { double dot = 0; for (int i = 0; i < lens.n_embd; i++) dot += (double) d[i] * b[i]; for (int i = 0; i < lens.n_embd; i++) d[i] -= (float) dot * b[i]; }
                    double sq = 0;
                    for (float v : d) sq += (double) v * v;
                    if (sq < 1e-4) continue;
                    for (auto & v : d) v = (float) (v / std::sqrt(sq));
                    basis.push_back(d);
                }
                twin.rewind(p);
                if (twin.n_past < p) twin.feed(t.data() + twin.n_past, p - twin.n_past);
                k.erase = basis; k.erase_lo = u.at("lo"); k.erase_hi = u.at("hi"); k.erased = 0;
                twin.feed(t.data() + p, n - p);
                k.erase.clear();
                const vec l = log_softmax(twin.logits(), lens.n_vocab);
                runs.push_back({{"kl", kl(base, l)}, {"lp", lps(l)}, {"top", top_of(l)}, {"rows", k.erased}});
                if (!seq.empty()) runs.back()["ans"] = answer_lp(l);
                twin.rewind(p);
            } else throw std::runtime_error("unknown run " + kind);
        }
        out["runs"] = runs;
        if (c.value("mirror", false)) {
            json m = json::array();
            for (int l : layers) { const vec g = transplant(l, &h0.at(l)); m.push_back({{"l", l}, {"lp", lps(g)}, {"top", top_of(g)}}); }
            const vec cold = transplant(-1, nullptr);
            out["mirror"] = m;
            out["cold"] = {{"lp", lps(cold)}, {"top", top_of(cold)}};
        }
        emit(out);
    }

    void reset() {
        probe_toks.clear();
        for (Mind * m : { &active, &twin }) { llama_memory_clear(llama_get_memory(m->ctx), true); m->n_past = 0; }
        toks.clear(); msgs.clear(); keep.clear(); prev_len = 0;
        emit({{"ev", "reset"}});
    }

    void handle(const json & c, bool busy) {
        const std::string k = c.value("cmd", "");
        if (k == "poke") poke(c);
        else if (k == "mirror") mirror(c);
        else if (k == "live") { const int l = c.value("layer", -1); live = std::find(layers.begin(), layers.end(), l) != layers.end() ? l : -1; }
        else if (k == "stop") stop = true;
        else if (busy) emit({{"ev", "error"}, {"msg", "Still answering. Press Stop first."}});
        else if (k == "ask") ask(c.value("text", ""), std::clamp(c.value("max", 400), 1, 4000));
        else if (k == "new") reset();
        else if (k == "probe") { if (!toks.empty()) reset(); probe(c); }
        else if (k == "words") {                           // token ids for plain words
            json a = json::array();
            for (const json & w : c.at("words")) a.push_back(tokenize(w.get<std::string>(), false));
            emit({{"ev", "words"}, {"ids", a}});
        }
    }
};

int main(int argc, char ** argv) {
    std::setlocale(LC_NUMERIC, "C");
    std::string path;
    int n_ctx = 4096, threads = 4, every = 2;
    for (int i = 1; i + 1 < argc; i += 2) {
        const std::string a = argv[i];
        if (a == "-m") path = argv[i + 1];
        else if (a == "-c") n_ctx = atoi(argv[i + 1]);
        else if (a == "-t") threads = std::max(1, atoi(argv[i + 1]));
        else if (a == "-e") every = std::max(1, atoi(argv[i + 1]));
    }
    llama_log_set([](ggml_log_level lv, const char * s, void *) { if (lv == GGML_LOG_LEVEL_ERROR) fputs(s, stderr); }, nullptr);
    llama_backend_init();
    static Engine e;
    emit({{"ev", "loading"}});
    e.lens.threads = threads;
    e.lens.load(path);
    auto mp = llama_model_default_params();
    mp.n_gpu_layers = 0;
    e.model = llama_model_load_from_file(path.c_str(), mp);
    if (!e.model) die("llama.cpp cannot load this model (architecture: " + e.lens.arch + ")");
    e.vocab = llama_model_get_vocab(e.model);
    if (llama_vocab_n_tokens(e.vocab) != e.lens.n_vocab) die("vocabulary size mismatch");
    e.n_layer = llama_model_n_layer(e.model);
    for (int l = every - 1; l < e.n_layer - 1; l += every) e.layers.push_back(l);
    e.layers.push_back(e.n_layer - 1);
    e.active.init(e.model, n_ctx, threads);
    e.twin.init(e.model, n_ctx, threads);
    e.blank.init(e.model, 256, threads);
    e.init_blank();
    e.n_ctx = n_ctx;
    emit({{"ev", "ready"}, {"arch", e.lens.arch}, {"layers", e.layers}, {"n_layer", e.n_layer}, {"ctx", n_ctx}});

    std::thread([] {
        std::string line;
        while (std::getline(std::cin, line)) {
            json j = json::parse(line, nullptr, false);
            if (!j.is_object()) continue;
            { std::lock_guard<std::mutex> lk(e.mu); e.inbox.push_back(j); }
            e.cv.notify_one();
        }
        { std::lock_guard<std::mutex> lk(e.mu); e.eof = true; }
        e.cv.notify_one();
    }).detach();
    json c;
    while (e.next_command(c, true)) {
        try { e.handle(c, false); }
        catch (const std::exception & x) { emit({{"ev", "error"}, {"msg", std::string("bad command: ") + x.what()}}); }
    }
    fflush(stdout);
    _Exit(0);
}
