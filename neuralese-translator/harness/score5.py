"""Amendment 5 scorer (transplant verifier vs old verifier on the same items).
usage: python3 harness/score5.py SPLIT MODEL TASK(chain|tree|table|table2) TAG
Gold intermediates (training CoT) are read only here: for scoring, and for the B3/B4 recovery check."""
import torch, json, sys, random, pickle, time, math, numpy as np
sys.path.insert(0, 'harness')
import model as M
import translator as T
import discover as D
import grow as G
import grow2 as G2
import verify_trans as VT
T.Verifier = VT.VerifierT          # new verifier class; old behaviour when 'trans' not in use
from task_table2 import chain_table2, T1 as TRUE_T1, T2 as TRUE_T2
from task_tree import chain_tree
from task_table import chain_table, T as TRUE_T

torch.set_num_threads(2); torch.manual_seed(0)
split, MODEL, TASK, TAG = sys.argv[1:5]; MODE = 'grow'
SEED = 20261214


def wilson(k, n, z=1.96):
    if n == 0: return (None, None)
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (round(max(0.0, (c - h) / d), 4), round(min(1.0, (c + h) / d), 4))


def rate(k, n):
    k, n = int(k), int(n)
    return dict(k=k, n=n, p=round(k / n, 4) if n else None, ci95=wilson(k, n))


t0 = time.time()
gold_fn = {'chain': M.chain, 'tree': chain_tree, 'table': chain_table, 'table2': chain_table2}[TASK]
model = M.GPT(); model.load_state_dict(torch.load(MODEL)); model.eval()
probs = [tuple(p) for p in json.load(open(f'data/{split}.json'))]
gold = torch.tensor([gold_fn(p) for p in probs])
state_path = f'results/a5_dev_state_{TAG}.pkl'
R = dict(config=dict(split=split, model=MODEL, task=TASK, mode=MODE, tag=TAG))
lines = []
log = lambda s: (print(s, flush=True), lines.append(s))

pre, lat, y0 = T.encode(model, probs)
dev_probs = [tuple(p) for p in json.load(open('data/dev.json'))]
dev_pre, _, _ = T.encode(model, dev_probs)
VT.CTX.update(lat=lat, host_probs=dev_probs, host_pre=dev_pre, same_split=(split == 'dev'))
correct = y0 == gold[:, 2]
R['model_accuracy'] = rate(correct.sum(), len(probs))

# ---------- vocabulary ----------
X = np.array(probs)
if split == 'dev':
    chosen, voc, grow_report = G2.grow2(model, probs, pre, lat, y0, log=log)
    R['grow_report'] = grow_report
    # scoring-only: map each symbolic latent's symbols to true values by majority on dev (fixed before any held-out run)
    symmap = {}
    for k in range(M.N_STEPS):
        if chosen[k] is not None and chosen[k].get('custom'):
            sy = chosen[k]['syms']; mp = {}
            for s_ in set(sy.tolist()) - {-1}:                     # -1 = no symbol (unsupported cluster)
                g = gold[torch.as_tensor(sy == s_), k].tolist(); mp[int(s_)] = max(set(g), key=g.count)
            symmap[k] = mp
            sup = sy >= 0
            R[f'D3_latent{k+1}'] = dict(m=len(mp), items_with_symbol=rate(sup.sum(), len(sy)),
                                        purity=rate(sum(mp[int(s_)] == int(gv) for s_, gv in zip(sy[sup], gold[torch.as_tensor(sup), k])), sup.sum()))
            spec = chosen[k]['custom']
            if TASK == 'table2' and spec['S2'] == (4,):
                agree = n = 0
                for s_, row in spec['G'].items():
                    for (cc,), v in row.items(): n += 1; agree += v == TRUE_T2[mp[int(s_)]][cc]
                R['D4_G_vs_T2'] = rate(agree, n)
else:
    st = pickle.load(open(state_path, 'rb')); chosen, voc, symmap = st['chosen'], st['voc'], st['symmap']
voc.activate()
T.consequence = G2.make_consequence(chosen, voc)
XA = voc.augment(X)
R['vocabulary'] = {k + 1: (None if chosen[k] is None else {x: chosen[k][x] for x in ('E', 'F', 'nmi', 'intervention', 'trials')}) for k in range(M.N_STEPS)}
R['primitives'] = [dict(name=p['name'], kind=p.get('kind', 'table'), S=[G.POS_NAMES[j] for j in p['S']], from_latent=p['from_latent']) for p in voc.prims]
rec = []
for k in range(M.N_STEPS):
    if chosen[k] is None or chosen[k].get('custom'): rec.append(None); continue
    ve = G.ev_masked(chosen[k]['_E'], XA); known = ve >= 0
    rec.append(dict(match_on_known=rate((ve[known] == gold[known, k].numpy()).sum(), known.sum()), known_frac=round(float(known.mean()), 4)))
R['recovered_true_intermediate'] = rec
# ---------- translation: new verifier and old verifier on the same items ----------
NEW, OLD = ('sub', 'int', 'trans'), ('sub', 'int')
dev_states = None if split == 'dev' else pickle.load(open(state_path, 'rb'))['translator']
outs = {}
for name, use in [('new', NEW), ('old', OLD)]:
    outs[name] = T.translate(model, probs, None if dev_states is None else dev_states[name], use=use)
if split == 'dev':
    pickle.dump(dict(chosen=chosen, voc=voc, symmap=symmap, translator={n: o['state'] for n, o in outs.items()}), open(state_path, 'wb'))

idxs = correct.nonzero().flatten().tolist()
fitems = {c: [] for c in ['clean', 'off_by_one', 'random']}
for i in idxs:
    r = random.Random(SEED + 1000 + i)
    for k in range(M.N_STEPS):
        g = int(gold[i, k])
        if k in symmap:
            inv = [s_ for s_, v in sorted(symmap[k].items()) if v == g]
            if not inv: continue
            g = inv[0]; others = [s_ for s_ in symmap[k] if symmap[k][s_] != symmap[k][g]]
            fitems['clean'].append((i, k, g)); fitems['off_by_one'].append((i, k, r.choice(others)))
            fitems['random'].append((i, k, r.choice(others))); continue
        fitems['clean'].append((i, k, g)); fitems['off_by_one'].append((i, k, (g + r.choice([1, -1])) % M.P))
        fitems['random'].append((i, k, r.choice([v for v in range(M.P) if v != g])))

for name, use in [('new', NEW), ('old', OLD)]:
    out = outs[name]
    acc = out['accepted'].clone()
    for k, mp in symmap.items():
        for i in range(len(probs)):
            if acc[i, k] >= 0: acc[i, k] = mp.get(int(acc[i, k]), -2)
    q = {}
    for k in range(M.N_STEPS):
        m = correct; cov = out['accepted'][m, k] >= 0
        q[f'latent{k+1}'] = dict(coverage=rate(cov.sum(), m.sum()), precision=rate((acc[m, k][cov] == gold[m, k][cov]).sum(), cov.sum()))
    cov = out['accepted'][correct] >= 0
    q['all'] = dict(coverage=rate(cov.sum(), correct.sum() * 3), precision=rate((acc[correct][cov] == gold[correct][cov]).sum(), cov.sum()))
    src = {}
    for i in range(len(probs)):
        for k in range(M.N_STEPS): src[out['src'][i][k]] = src.get(out['src'][i][k], 0) + 1
    vf = {}
    for c, items in fitems.items():
        res = out['ver'].check_batch(probs, pre, y0, items, use)
        rej = [not x['ok'] for x in res]
        vf[c] = dict(rate(sum(rej), len(items)), metric='false_reject' if c == 'clean' else 'detection',
                     by_latent={k + 1: rate(sum(rj for rj, it in zip(rej, items) if it[1] == k), sum(1 for it in items if it[1] == k)) for k in range(M.N_STEPS)})
        if name == 'new':
            vf[c]['trans_unseparated'] = sum(1 for x in res if x.get('trans_separated') is False)
    R[f'verifier_{name}'] = dict(translation_correct_items=q, accepted_by_stage=src, faults=vf, verifier_calls=out['verifier_calls'])
out = outs['new']; acc = out['accepted'].clone()
for k, mp in symmap.items():
    for i in range(len(probs)):
        if acc[i, k] >= 0: acc[i, k] = mp.get(int(acc[i, k]), -2)
ex = []
for i in idxs[:4]:
    a, o1, b, o2, c, o3, d = probs[i]
    gl = []
    for k in range(M.N_STEPS):
        what = chosen[k]['E'] if chosen[k] else 'unexplained'
        gl.append(f'latent {k+1}: {what} = {int(acc[i, k])}' if acc[i, k] >= 0 else f'latent {k+1}: abstain')
    ex.append(dict(problem=f'a={a} o1={M.OPS[o1]} b={b} o2={M.OPS[o2]} c={c} o3={M.OPS[o3]} d={d}',
                   glosses=gl, gold=gold[i].tolist(), answer=int(y0[i])))
R['examples'] = ex
R['discovery_log'] = lines
R['wall_seconds'] = round(time.time() - t0, 1)
json.dump(R, open(f'results/a5_{split}_{TAG}.json', 'w'), indent=1)
for name in ('new', 'old'):
    v = R[f'verifier_{name}']
    print(name, {s: (x['coverage']['k'], x['coverage']['n'], x['precision']['k'], x['precision']['n']) for s, x in v['translation_correct_items'].items()})
    print('  faults', {c: (x['k'], x['n'], {k: (y['k'], y['n']) for k, y in x['by_latent'].items()}) for c, x in v['faults'].items()})
