"""A self-contained runner for latent reasoning models: an explicit adapter object (Runner) plus the A11 translator loop.
- Runner.prefix / tail / lens_num are copies of audit.prefix / tail / lens_num with the model-specific parts as attributes
  (projection, latent count, answer extractor, lens dtype, text suffix) instead of a module-level codi_model.
- translate() is audit11.audit11's loop, copied, with an optional correctness gate (gate=False = audit14/audit16 behaviour).
- Pure helpers (expression generator, twins, tiers, scoring) are imported from audit11/audit unchanged; no module is replaced.
test_latent_runner.py checks that translate() with a CODI-GPT2 adapter reproduces A14's frozen rows exactly."""
import copy, json, re, sys, time
import torch, torch.nn as nn
sys.path.insert(0, '/home/claude/codi_real')
import audit as A
from audit11 import occurrences, rep_index, make_twins, expressions, judge, tier_r, show, fclass, qocc, constant_decoy, concept

NUM_RE = re.compile(r'^-?\d+(?:\.\d+)?$')


def last_number(sentence):
    nums = re.findall(r'-?\d+\.?\d*', sentence.replace(',', ''))
    return float(nums[-1]) if nums else float('inf')


class Runner:
    def __init__(self, model, prj, tok, bot, eot, vocab, n_lat=6, extract=last_number, lens_dtype=torch.float32, suffix='', name='', max_new=24):
        self.model, self.prj, self.tok = model, prj, tok
        self.bot, self.eot, self.vocab, self.n_lat = bot, eot, vocab, n_lat
        self.extract, self.lens_dtype, self.suffix, self.name, self.max_new = extract, lens_dtype, suffix, name, max_new

    @torch.no_grad()
    def prefix(self, q):
        x = self.tok(q.strip().replace('  ', ' ') + self.suffix, return_tensors='pt')['input_ids']
        x = torch.cat([x, torch.tensor([[self.bot]])], 1)
        out = self.model(input_ids=x, use_cache=True, output_hidden_states=True)
        return out.past_key_values, out.hidden_states[-1][:, -1:, :]

    @torch.no_grad()
    def tail(self, pkv0, h0, override=None, max_new=None):
        """Latent loop + greedy decode from a cached prefix. override = {i: fed latent vector}. Returns (answer, fed latents, hiddens)."""
        model, prj, tok = self.model, self.prj, self.tok
        max_new = self.max_new if max_new is None else max_new
        pkv = copy.deepcopy(pkv0)
        lat = prj(h0); feds, hids = [], [h0[0, 0]]
        for i in range(self.n_lat):
            if override and i in override: lat = override[i].view(1, 1, -1).to(lat.dtype)
            feds.append(lat[0, 0].clone())
            out = model(inputs_embeds=lat, use_cache=True, output_hidden_states=True, past_key_values=pkv)
            pkv = out.past_key_values; h = out.hidden_states[-1][:, -1:, :]; hids.append(h[0, 0].clone()); lat = prj(h)
        emb = model.get_input_embeddings()(torch.tensor([[self.eot]])); toks = []
        for _ in range(max_new):
            out = model(inputs_embeds=emb, use_cache=True, past_key_values=pkv); pkv = out.past_key_values
            nxt = int(out.logits[0, -1, :self.vocab - 1].argmax())
            if nxt == tok.eos_token_id: break
            toks.append(nxt); emb = model.get_input_embeddings()(torch.tensor([[nxt]]))
        return self.extract(tok.decode(toks)), torch.stack(feds), torch.stack(hids)

    @torch.no_grad()
    def lens_top(self, vec, k=5):
        logits = self.model.lm_head(vec.view(1, -1).to(self.lens_dtype))[0, :self.vocab - 3]
        return [self.tok.decode([t]) for t in logits.topk(k).indices.tolist()]

    def lens_num(self, h):
        t = self.lens_top(h, 1)[0].strip()
        return float(t) if NUM_RE.match(t) else None


def translate(R, ids, out_path, load_data=A.load_data, gate=False, log=True):
    """audit11.audit11's loop with R in place of (M, codi_model); gate=False translates every problem (as audit14/audit16)."""
    df, _ = load_data(); rows, t0 = [], time.time()
    for n_, i in enumerate(ids):
        q = df.question[i]; gold = A.gold_of(df, i); steps = A.parse_program(df.answer[i]); gold_ok = A.program_ok(steps, gold)
        occ = occurrences(q); qvals = [v for _, v in occ]; rep = rep_index(occ)
        pkv, h0 = R.prefix(q); y0, feds, hids = R.tail(pkv, h0)
        nums = [R.lens_num(hids[k]) for k in range(R.n_lat)]
        row = dict(problem=i, correct=A.close(y0, gold), gold_program_ok=gold_ok, nums=nums, values=[], twins=[],
                   repeated=sorted(rep), n_occ=len(occ))
        if (row['correct'] or not gate) and any(v is not None for v in nums):
            twin_runs = []
            for tq, k, x, x2 in make_twins(q):
                tpkv, th0 = R.prefix(tq); yt, tfeds, thids = R.tail(tpkv, th0)
                twin_runs.append(dict(k=k, x=x, x2=x2, answer=yt, nums=[R.lens_num(thids[j]) for j in range(R.n_lat)], feds=tfeds))
            row['twins'] = [{a: b for a, b in t.items() if a != 'feds'} for t in twin_runs]
            for N in sorted({v for v in nums if v is not None}):
                carriers = [c for c, v in enumerate(nums) if v is not None and A.close(v, N)]
                med = {}
                def mediation(j):
                    if j not in med:
                        tr = twin_runs[j]
                        ya = R.tail(pkv, h0, {c: tr['feds'][c] for c in carriers})[0]
                        med[j] = bool(A.close(ya, tr['answer']) and not A.close(tr['answer'], y0))
                    return med[j]
                entry = dict(value=N, carriers=carriers, candidates=[])
                for E in expressions(q, N):
                    ch, inv = judge(E, N, carriers, twin_runs); tr_ = tier_r(E, carriers, ch, inv)
                    r = dict(expr=show(E, rep), cls=fclass(E, len(occ)), change=ch, invariance=inv, own_carriers=tr_['own'],
                             uses_repeated=any(o in rep for o in qocc(E)), **{a: tr_[a] for a in ('all_change_tracked', 'covered', 'tierR', 'tierR_a10')})
                    if r['tierR'] or r['tierR_a10']:
                        r['mediated'] = [c['twin'] for c in ch if mediation(c['twin'])]
                        r['tierC'] = len(r['mediated']) > 0
                        r['concept'] = concept(steps, gold_ok, N, ch, twin_runs, qvals)
                        D = constant_decoy(E, ch)
                        if D is None: r['decoy'] = dict(expr=None, testable=False, tierR=False)
                        else:
                            dch, dinv = judge(D, N, carriers, twin_runs); dt = tier_r(D, carriers, dch, dinv)
                            r['decoy'] = dict(expr=show(D, rep), testable=len(dch) >= 2, tierR=dt['tierR'])
                    entry['candidates'].append(r)
                entry['mediation'] = med
                row['values'].append(entry)
        rows.append(row)
        if log: print(n_, i, round(time.time() - t0), 's', flush=True)
    json.dump(rows, open(out_path, 'w'))
    return rows


def coconut_runner(ckpt='/home/claude/coconut_ckpt'):
    """ModalityDance/latent-tts-coconut: plain GPT-2 (COCONUTGPT2 adds only config fields); identity projection; question + "\\n";
    up to 64 answer tokens (24 truncated 14 of 300 dev answers, which sometimes write a <<...>> step first)."""
    from transformers import GPT2Config, GPT2LMHeadModel, GPT2TokenizerFast
    from safetensors.torch import load_file
    torch.set_num_threads(2)
    model = GPT2LMHeadModel(GPT2Config.from_dict(json.load(open(f'{ckpt}/config.json'))))
    missing, unexpected = model.load_state_dict(load_file(f'{ckpt}/model.safetensors'), strict=False)
    missing = [m for m in missing if not m.endswith(('attn.bias', 'attn.masked_bias')) and m != 'lm_head.weight']
    assert not missing and not unexpected, (missing, unexpected)
    model.tie_weights(); model.eval()
    tok = GPT2TokenizerFast.from_pretrained(ckpt)
    bot, eot = tok.convert_tokens_to_ids('<|start-latent|>'), tok.convert_tokens_to_ids('<|end-latent|>')
    assert (bot, eot) == (50257, 50258) and tok.convert_tokens_to_ids('<|latent|>') == 50259
    return Runner(model, nn.Identity(), tok, bot, eot, 50260, n_lat=6, lens_dtype=torch.float32, suffix='\n', name='coconut-gpt2', max_new=64)


def codi_gpt2_runner():
    """CODI-GPT2 (A13 setup) as an adapter, used to check translate() against frozen rows."""
    sys.path.insert(0, '/home/claude/codi_gpt2')
    import codi_gpt2_model as G2
    model, prj, tok, ids = G2.load()
    return Runner(model, prj, tok, ids['bot'], ids['eot'], ids['vocab'], n_lat=G2.N_LAT, extract=G2.extract,
                  lens_dtype=torch.bfloat16, name='codi-gpt2')
