"""Scoring harness. Gold intermediates are used ONLY here.
usage: python3 harness/score.py dev|heldout"""
import torch, json, sys, random, math, time, pickle
sys.path.insert(0, 'harness')
from model import *
from translator import translate, Verifier, SEED

torch.set_num_threads(2); torch.manual_seed(0)


def wilson(k, n, z=1.96):
    if n == 0: return (float('nan'), float('nan'))
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (round((c - h) / d, 4), round((c + h) / d, 4))


def rate(k, n):
    k, n = int(k), int(n)
    return dict(k=int(k), n=int(n), p=round(k / n, 4) if n else None, ci95=wilson(k, n))


import os
split = sys.argv[1]
MODEL = sys.argv[2] if len(sys.argv) > 2 else 'results/model.pt'
LIMIT = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3] != '0' else None
USE = ('sub', 'int') if os.environ.get('USE') == 'causal' else ('sub', 'pred', 'int')
TAG = os.environ.get('TAG', '') + ('_smoke' if LIMIT else '')
STATE_SPLIT = 'dev'
t0 = time.time()
model = GPT(); model.load_state_dict(torch.load(MODEL)); model.eval()
probs = [tuple(p) for p in json.load(open(f'data/{split}.json'))][:LIMIT]
gold = torch.tensor([chain(p) for p in probs])                   # (N,3)
dev_state = None
if split != 'dev':
    dev_state = pickle.load(open(f'results/dev_state{TAG}.pkl', 'rb'))

R = {}
# ---------- main translation, plus no-repair condition ----------
out = translate(model, probs, dev_state, use=USE)
out_norep = translate(model, probs, dev_state, stages=('G',), use=USE)
R['config'] = dict(model=MODEL, use=USE, split=split, tag=TAG)
if split == 'dev':
    pickle.dump(out['state'], open(f'results/dev_state{TAG}.pkl', 'wb'))
y0 = out['y0']; correct = (y0 == gold[:, 2])
R['model_accuracy'] = rate(correct.sum(), len(probs))

# ---------- necessity ablation ----------
with torch.no_grad():
    mean_lat = (dev_state or out['state'])['proto0'].mean(1)   # (3,d) mean over values ~ mean latent
    for name, vecs in [('mean_latent', mean_lat), ('zero_latent', torch.zeros_like(mean_lat))]:
        ov = {k: vecs[k][None].expand(len(probs), -1) for k in range(N_STEPS)}
        _, a = run_latent(model, out['pre'], override=ov)
        R[f'ablate_{name}_accuracy'] = rate((a.argmax(-1) == gold[:, 2]).sum(), len(probs))

# ---------- translation quality (scored on correctly answered items) ----------
def quality(o, mask, tag):
    res = {}
    for k in range(N_STEPS):
        m = mask
        lens_ok = (o['lens_top1'][m, k] == gold[m, k]).sum()
        accd = o['accepted'][m, k] >= 0
        prec = (o['accepted'][m, k][accd] == gold[m, k][accd]).sum()
        res[f'step{k+1}'] = dict(lens_top1_acc=rate(lens_ok, m.sum()),
                                 coverage=rate(accd.sum(), m.sum()),
                                 precision=rate(prec, accd.sum()),
                                 correct_and_covered=rate(prec, m.sum()))
    m = mask
    accd = o['accepted'][m] >= 0
    res['all_steps'] = dict(lens_top1_acc=rate((o['lens_top1'][m] == gold[m]).sum(), m.sum() * 3),
                            coverage=rate(accd.sum(), m.sum() * 3),
                            precision=rate((o['accepted'][m][accd] == gold[m][accd]).sum(), accd.sum()))
    return res

R['translation_correct_items'] = quality(out, correct, 'full')
R['unidentifiable_item_steps'] = int(sum(sum(consequence(probs[i], k, a) != consequence(probs[i], k, int(gold[i, k])) for a in range(P)) < 3
                                         for i in correct.nonzero().flatten().tolist() for k in range(N_STEPS)))
R['translation_correct_items_no_repair'] = quality(out_norep, correct, 'norep')
R['translation_incorrect_items_exploratory'] = quality(out, ~correct, 'full') if (~correct).sum() else None
src_counts = {}
for i in range(len(probs)):
    for k in range(N_STEPS):
        s = out['src'][i][k]; src_counts[s] = src_counts.get(s, 0) + 1
R['accepted_by_stage'] = src_counts
R['verifier_calls'] = dict(full=out['verifier_calls'], no_repair=out_norep['verifier_calls'])

# ---------- fault injection against the final verifier ----------
ver = out['ver']
idxs = correct.nonzero().flatten().tolist()
faults = {}
fitems = {c: [] for c in ['clean', 'off_by_one', 'random', 'step_swap']}
for i in idxs:
    r = random.Random(SEED + 1000 + i)
    for k in range(N_STEPS):
        g = int(gold[i, k])
        fitems['clean'].append((i, k, g))
        fitems['off_by_one'].append((i, k, (g + r.choice([1, -1])) % P))
        fitems['random'].append((i, k, r.choice([v for v in range(P) if v != g])))
        other = int(gold[i, (k + 1) % N_STEPS])
        if other != g: fitems['step_swap'].append((i, k, other))   # applicability rule
for use_name, use in [('full', ('sub', 'pred', 'int')), ('sub_only', ('sub',)), ('pred_only', ('pred',)),
                      ('sub_int', ('sub', 'int')), ('causal_sub_int', ('sub', 'int'))][:4]:
    faults[use_name] = {}
    for c, items in fitems.items():
        res = ver.check_batch(probs, out['pre'], y0, items, use)
        rej = sum(not x['ok'] for x in res)
        ident_item = [sum(consequence(probs[i], k, a) != consequence(probs[i], k, int(gold[i, k])) for a in range(P)) >= 3
                      for i, k, v in items]
        rej_ident = sum((not x['ok']) and f for x, f in zip(res, ident_item)); n_ident = sum(ident_item)
        ident = sum(consequence(probs[i], k, v) == consequence(probs[i], k, int(gold[i, k])) for i, k, v in items) if c != 'clean' else 0
        faults[use_name][c] = dict(rate(rej, len(items)), metric='false_reject' if c == 'clean' else 'detection',
                                   behaviourally_identical=int(ident),
                                   on_identifiable_items=rate(rej_ident, n_ident))
R['verifier_faults'] = faults

# ---------- malformed glosses: no crash, safe reject ----------
mal = [(-1, 3), (3, 3), (0, 23), (0, -5), ('x', 1), (1, 2.5)]
mres = []
for k, v in mal:
    try:
        r_ = ver.check(probs[0], out['pre'][0], int(y0[0]), k, v, 0)
        mres.append(dict(k=str(k), v=str(v), crashed=False, rejected=not r_['ok']))
    except Exception as e:
        mres.append(dict(k=str(k), v=str(v), crashed=True, err=repr(e)))
R['malformed'] = mres

# ---------- swap test: same gloss, different latent ----------
acc = out['accepted']; lat = out['lat']
from translator import answers_with
sw_idx, sw_k, sw_vec = [], [], []
by_kv = {}
for j in idxs:
    for k in range(N_STEPS):
        if acc[j, k] >= 0: by_kv.setdefault((k, int(acc[j, k])), []).append(j)
for i in idxs:
    r = random.Random(SEED + 5000 + i)
    for k in range(N_STEPS):
        v = int(acc[i, k])
        if v < 0: continue
        partners = [j for j in by_kv[(k, v)] if j != i]
        if not partners: continue
        j = r.choice(partners)
        sw_idx.append(i); sw_k.append(k); sw_vec.append(lat[j, k])
swap = [0, 0]; swap_k = {k: [0, 0] for k in range(N_STEPS)}
if sw_idx:
    a = answers_with(model, out['pre'], sw_idx, sw_k, torch.stack(sw_vec))
    for i, k, ar in zip(sw_idx, sw_k, a.tolist()):
        same = int(ar == int(y0[i])); swap[0] += same; swap[1] += 1; swap_k[k][0] += same; swap_k[k][1] += 1
R['swap_test_answer_preserved'] = dict(all=rate(*swap), **{f'step{k+1}': rate(*swap_k[k]) for k in swap_k})
R['wall_seconds'] = round(time.time() - t0, 1)

# example translations
ex = []
for i in idxs[:5]:
    a, o1, b, o2, c, o3, d = probs[i]
    ex.append(dict(problem=f"(({a} {OPS[o1]} {b}) {OPS[o2]} {c}) {OPS[o3]} {d} mod {P}",
                   glosses=[f"After step {k+1}, the running value is {int(acc[i,k])}" if acc[i, k] >= 0
                            else f"Step {k+1}: untranslatable (abstain)" for k in range(N_STEPS)],
                   gold=gold[i].tolist(), answer=int(y0[i])))
R['examples'] = ex
json.dump(R, open(f'results/{split}_results{TAG}.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in R.items() if k not in ('examples',)}, indent=1)[:6000])
