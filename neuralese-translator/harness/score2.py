"""Amendment 2 scorer.
usage: python3 harness/score2.py SPLIT MODEL TASK(chain|tree) MODE(discover|given) TAG
Gold intermediates (training CoT) are read only here: for scoring, and for the B3/B4 recovery check."""
import torch, json, sys, random, pickle, time, math, numpy as np
sys.path.insert(0, 'harness')
import model as M
import translator as T
import discover as D
from task_tree import chain_tree

torch.set_num_threads(2); torch.manual_seed(0)
split, MODEL, TASK, MODE, TAG = sys.argv[1:6]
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
gold_fn = M.chain if TASK == 'chain' else chain_tree
model = M.GPT(); model.load_state_dict(torch.load(MODEL)); model.eval()
probs = [tuple(p) for p in json.load(open(f'data/{split}.json'))]
gold = torch.tensor([gold_fn(p) for p in probs])
state_path = f'results/a2_dev_state_{TAG}.pkl'
R = dict(config=dict(split=split, model=MODEL, task=TASK, mode=MODE, tag=TAG))
lines = []
log = lambda s: (print(s, flush=True), lines.append(s))

pre, lat, y0 = T.encode(model, probs)
correct = y0 == gold[:, 2]
R['model_accuracy'] = rate(correct.sum(), len(probs))

# ---------- vocabulary ----------
if MODE == 'discover':
    if split == 'dev':
        vocab = D.discover(model, probs, pre, lat, y0, log=log)
    else:
        vocab = pickle.load(open(state_path, 'rb'))['vocab']
    T.consequence = D.make_consequence(vocab)     # translator now uses the discovered readouts
    R['vocabulary'] = [dict(latent=v['k'] + 1,
                            chosen=None if v['chosen'] is None else {x: v['chosen'][x] for x in ('E', 'F', 'nmi', 'intervention', 'trials')},
                            candidates=[{x: c[x] for x in ('E', 'nmi', 'F', 'intervention', 'trials', 'n_readouts')} for c in v['candidates']])
                       for v in vocab]
    # B3/B4: does the chosen E equal the training-CoT intermediate extensionally on this split?
    X = np.array(probs)
    R['recovered_true_intermediate'] = [bool(v['chosen'] is not None and
                                             (D.ev(v['chosen']['_E'], X) == gold[:, v['k']].numpy()).all()) for v in vocab]
else:
    vocab = None                                   # given vocabulary: model.consequence (left-to-right chain)

# ---------- translation ----------
dev_state = None if split == 'dev' else pickle.load(open(state_path, 'rb'))['translator']
out = T.translate(model, probs, dev_state, use=('sub', 'int'))
if split == 'dev':
    pickle.dump(dict(vocab=vocab, translator=out['state']), open(state_path, 'wb'))

acc = out['accepted']
q = {}
for k in range(M.N_STEPS):
    m = correct
    cov = acc[m, k] >= 0
    q[f'latent{k+1}'] = dict(lens_top1_acc=rate((out['lens_top1'][m, k] == gold[m, k]).sum(), m.sum()),
                             coverage=rate(cov.sum(), m.sum()),
                             precision=rate((acc[m, k][cov] == gold[m, k][cov]).sum(), cov.sum()))
cov = acc[correct] >= 0
q['all'] = dict(coverage=rate(cov.sum(), correct.sum() * 3),
                precision=rate((acc[correct][cov] == gold[correct][cov]).sum(), cov.sum()))
R['translation_correct_items'] = q
src = {}
for i in range(len(probs)):
    for k in range(M.N_STEPS): src[out['src'][i][k]] = src.get(out['src'][i][k], 0) + 1
R['accepted_by_stage'] = src

# ---------- verifier faults (final verifier, causal-only) ----------
idxs = correct.nonzero().flatten().tolist()
fitems = {c: [] for c in ['clean', 'off_by_one', 'random']}
for i in idxs:
    r = random.Random(SEED + 1000 + i)
    for k in range(M.N_STEPS):
        g = int(gold[i, k])
        fitems['clean'].append((i, k, g)); fitems['off_by_one'].append((i, k, (g + r.choice([1, -1])) % M.P))
        fitems['random'].append((i, k, r.choice([v for v in range(M.P) if v != g])))
R['verifier_faults'] = {}
for c, items in fitems.items():
    res = out['ver'].check_batch(probs, pre, y0, items, ('sub', 'int'))
    R['verifier_faults'][c] = dict(rate(sum(not x['ok'] for x in res), len(items)),
                                   metric='false_reject' if c == 'clean' else 'detection')

ex = []
for i in idxs[:4]:
    a, o1, b, o2, c, o3, d = probs[i]
    gl = []
    for k in range(M.N_STEPS):
        what = (vocab[k]['chosen']['E'] if vocab and vocab[k]['chosen'] else f'running value after step {k+1}')
        gl.append(f'latent {k+1}: {what} = {int(acc[i, k])}' if acc[i, k] >= 0 else f'latent {k+1}: abstain')
    ex.append(dict(problem=f'a={a} o1={M.OPS[o1]} b={b} o2={M.OPS[o2]} c={c} o3={M.OPS[o3]} d={d}',
                   glosses=gl, gold=gold[i].tolist(), answer=int(y0[i])))
R['examples'] = ex
R['discovery_log'] = lines
R['wall_seconds'] = round(time.time() - t0, 1)
json.dump(R, open(f'results/a2_{split}_{TAG}.json', 'w'), indent=1)
print(json.dumps({k: R[k] for k in ('model_accuracy', 'recovered_true_intermediate', 'accepted_by_stage', 'wall_seconds') if k in R}))
for k, v in q.items(): print(k, {m: (x['k'], x['n']) for m, x in v.items()})
print({c: (x['k'], x['n']) for c, x in R['verifier_faults'].items()})
