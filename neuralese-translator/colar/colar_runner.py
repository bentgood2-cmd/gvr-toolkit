"""CoLaR adapter (ModalityDance/latent-tts-colar, MIT; Llama-3.2-1B base) and a translator loop for models that choose their own
number of thoughts. Modelled on LatentTTS (github.com/ModalityDance/LatentTTS: src/models/colar.py, src/generation_mixin.py,
src/infer_llama.py): prompt 'Question: {q} Let's think step by step:(Thinking speed: S)###' without special tokens; at each step the
lm_head's greedy token decides whether thinking ends ('###'); otherwise the next input is lt_head(last hidden) * latent_embedding_std;
after the second '###' the answer is decoded greedily and read after 'Answer:'."""
import sys, re, copy, time, json, torch, torch.nn as nn
sys.path.insert(0, '/home/claude/coconut'); sys.path.insert(1, '/home/claude/codi_real')
import latent_runner as LR
import audit as A
from transformers import AutoTokenizer, LlamaForCausalLM
from safetensors.torch import load_file
CKPT = '/home/claude/colar_ckpt'
NUM_RE = re.compile(r'^-?\d+(\.\d+)?$')


class LatentHead(nn.Module):                                   # as LatentTTS src/models/colar.py
    def __init__(self, d, inter):
        super().__init__()
        self.fc = nn.Sequential(nn.Linear(d, inter), nn.GELU(), nn.Linear(inter, inter), nn.LayerNorm(inter)); self.mean = nn.Linear(inter, d)
    def forward(self, x): return self.mean(self.fc(x))


def colar_extract(s):                                           # as LatentTTS src/paths.py colar_extract_answer_number
    try: return float(s.strip('#').split('Answer:')[-1])
    except ValueError: return float('inf')


class ColarRunner:
    """Same interface as latent_runner.Runner. n_lat is None for a free run (stop at '###', at most max_lat) and an int to force
    exactly that many thoughts. tail() returns (answer, fed latents, lens inputs); the lens reads lm_head of the fed latent
    (lens='latent') or of the last hidden state at that step (lens='hidden')."""
    def __init__(self, speed=2, max_lat=64, max_new=32, lens='latent', dtype=torch.bfloat16):
        self.tok = AutoTokenizer.from_pretrained(CKPT)
        cfg_d = json.load(open(f'{CKPT}/config.json'))
        self.model = LlamaForCausalLM.from_pretrained(CKPT, torch_dtype=dtype); self.model.eval()
        sd = load_file(f'{CKPT}/model.safetensors'); self.lt = LatentHead(cfg_d['hidden_size'], cfg_d['latent_intermediate_size']).to(dtype)
        self.lt.load_state_dict({k[len('lt_head.'):]: v for k, v in sd.items() if k.startswith('lt_head.')}); self.lt.eval(); del sd
        self.std = cfg_d['latent_embedding_std']; self.end = self.tok.convert_tokens_to_ids('###'); self.latent_id = self.tok.convert_tokens_to_ids('<|latent|>')
        self.speed, self.max_lat, self.max_new, self.lens, self.dtype = speed, max_lat, max_new, lens, dtype
        self.n_lat = None; self.dynamic = True; self.name = f'colar-llama-speed{speed}'
        self.eos = set([self.tok.eos_token_id] + list(self.model.config.eos_token_id if isinstance(self.model.config.eos_token_id, list) else [self.model.config.eos_token_id]))

    @torch.no_grad()
    def prefix(self, q):
        text = f"Question: {q.strip().replace('  ', ' ')} Let's think step by step:(Thinking speed: {self.speed})###"
        x = self.tok(text, add_special_tokens=False, return_tensors='pt')['input_ids']
        out = self.model(input_ids=x, use_cache=True, output_hidden_states=True)
        return out.past_key_values, (out.hidden_states[-1][:, -1:, :], out.logits[:, -1, :])

    @torch.no_grad()
    def tail(self, pkv0, h0, override=None, max_new=None):
        model = self.model; pkv = copy.deepcopy(pkv0); h, logits = h0
        feds, lens_in, i = [], [], 0
        while True:
            if self.n_lat is None:
                if int(logits[0].argmax()) == self.end or i >= self.max_lat: break
            elif i >= self.n_lat: break
            lat = self.lt(h) * self.std
            if override and i in override: lat = override[i].view(1, 1, -1).to(lat.dtype)
            feds.append(lat[0, 0].clone()); lens_in.append(lat[0, 0].clone() if self.lens == 'latent' else h[0, 0].clone())
            out = model(inputs_embeds=lat, use_cache=True, output_hidden_states=True, past_key_values=pkv)
            pkv = out.past_key_values; h = out.hidden_states[-1][:, -1:, :]; logits = out.logits[:, -1, :]; i += 1
        emb = model.get_input_embeddings()(torch.tensor([[self.end]])); toks = []
        for _ in range(self.max_new if max_new is None else max_new):
            out = model(inputs_embeds=emb, use_cache=True, past_key_values=pkv); pkv = out.past_key_values
            nxt = int(out.logits[0, -1].argmax())
            if nxt in self.eos: break
            toks.append(nxt); emb = model.get_input_embeddings()(torch.tensor([[nxt]]))
        d = feds[0].shape[-1] if feds else model.config.hidden_size
        return colar_extract(self.tok.decode(toks)), (torch.stack(feds) if feds else torch.zeros(0, d)), (torch.stack(lens_in) if lens_in else torch.zeros(0, d))

    @torch.no_grad()
    def lens_top(self, vec, k=5):
        logits = self.model.lm_head(vec.view(1, -1).to(self.dtype))[0]
        return [self.tok.decode([t]) for t in logits.topk(k).indices.tolist()]

    def lens_num(self, h):
        t = self.lens_top(h, 1)[0].strip()
        return float(t) if NUM_RE.match(t) else None


def translate_dyn(R, ids, out_path, load_data=A.load_data, gate=False, log=True):
    """latent_runner.translate, copied, for runners that choose their own number of thoughts (R.dynamic = True): the original run is
    free (R.n_lat = None); its thought count is then fixed for that problem's twins and patched runs, and recorded as row['n_lat'].
    For a runner without R.dynamic it does exactly what latent_runner.translate does (test_translate_dyn.py)."""
    occurrences, rep_index, make_twins, expressions, judge, tier_r, show, fclass, qocc, concept, constant_decoy = (
        LR.occurrences, LR.rep_index, LR.make_twins, LR.expressions, LR.judge, LR.tier_r, LR.show, LR.fclass, LR.qocc, LR.concept, LR.constant_decoy)
    dyn = getattr(R, 'dynamic', False)
    df, _ = load_data(); rows, t0 = [], time.time()
    for n_, i in enumerate(ids):
        q = df.question[i]; gold = A.gold_of(df, i); steps = A.parse_program(df.answer[i]); gold_ok = A.program_ok(steps, gold)
        occ = occurrences(q); qvals = [v for _, v in occ]; rep = rep_index(occ)
        if dyn: R.n_lat = None
        pkv, h0 = R.prefix(q); y0, feds, hids = R.tail(pkv, h0)
        if dyn: R.n_lat = len(feds)
        nums = [R.lens_num(hids[k]) for k in range(R.n_lat)]
        row = dict(problem=i, correct=A.close(y0, gold), gold_program_ok=gold_ok, nums=nums, values=[], twins=[],
                   repeated=sorted(rep), n_occ=len(occ))
        if dyn: row['n_lat'] = R.n_lat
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
        if dyn: R.n_lat = None
        if log: print(n_, i, round(time.time() - t0), 's', flush=True)
    json.dump(rows, open(out_path, 'w'))
    return rows
