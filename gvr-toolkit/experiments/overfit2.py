"""Overfitting defense, part 2: a consensus 'strange loop' where candidate patches vote and
credibility re-weights the vote."""

# Working on overfitting: a patch that passes the VISIBLE tests but is actually wrong.
# Baseline: accept the first patch that passes the public tests. Mitigations tested:
#   (T) threshold  - only accept if the verifier's calibrated confidence > tau, else abstain.
#   (C) consensus  - run every public-passing patch on fresh inputs; keep only patches that agree
#                    with the majority behaviour (reject overfit outliers). No true spec needed.
#   (C+T) both.
# Metric: precision = of the patches we SHIP, how many are truly correct; coverage = how often we ship.
import numpy as np
from code_patcher import TASKS, MLP

SAFE = {'len': len, 'abs': abs, 'range': range, 'sum': sum}
def make(msrc, fn):
    ns = {}
    try: exec(msrc, dict(SAFE), ns); return ns[fn]
    except Exception: return None
def out(f, a):
    try: return f(*a)
    except Exception: return 'ERR'

GEN = {'maxi':2,'mini':2,'is_even':1,'is_odd':1,'at_least':2,'below':2,'tri':1,'square':1,
       'avg':2,'both':2,'inc':1,'mod3':1,'ge0':1,'nonempty':1}
def inp(name, r):
    if name == 'both': return (bool(r.integers(0,2)), bool(r.integers(0,2)))
    if name == 'nonempty': return (list(range(int(r.integers(0,5)))),)
    if name in ('tri','mod3'): return (int(r.integers(0,12)),)
    return tuple(int(r.integers(-9,10)) for _ in range(GEN[name]))

def prep(seed):
    tasks = []
    for t in TASKS:
        r = np.random.default_rng(hash(t['name']) % 9991 + seed)
        hidden = [inp(t['name'], r) for _ in range(24)]
        pub    = [inp(t['name'], r) for _ in range(6)]
        fresh  = [inp(t['name'], r) for _ in range(16)]
        muts = []
        for (msrc, feat, _) in t['mutants']:
            f = make(msrc, t['fname'])
            correct = f is not None and all(out(f, a) == t['ref'](*a) for a in hidden)
            pub_ok = [f is not None and all(out(f, a) == t['ref'](*a) for a in pub[:n]) for n in range(1, 7)]
            ofr = tuple(out(f, a) for a in fresh) if f is not None else None
            muts.append(dict(feat=feat, correct=correct, pub=pub_ok, fresh=ofr))
        tasks.append(dict(name=t['name'], muts=muts))
    return tasks

def consensus_ok(pool):
    """patches in pool that agree with the majority behaviour on every fresh input"""
    runs = [m for m in pool if m['fresh'] is not None]
    if not runs: return []
    maj = []
    for k in range(len(runs[0]['fresh'])):
        vals = [m['fresh'][k] for m in runs]
        maj.append(max(set(vals), key=vals.count))
    return [m for m in runs if all(m['fresh'][k] == maj[k] for k in range(len(maj)))]

def evaluate(seed, n_pub, tau):
    tasks = prep(seed); r = np.random.default_rng(seed); perm = r.permutation(len(tasks))
    test = [tasks[i] for i in perm[:5]]; train = [tasks[i] for i in perm[5:]]
    X = np.array([m['feat'] for t in train for m in t['muts']]); y = np.array([1.0 if m['correct'] else 0.0 for t in train for m in t['muts']])
    V = MLP(X.shape[1], seed); V.fit(X, y)
    res = {k: {'ship': 0, 'correct': 0} for k in ['baseline', 'threshold', 'consensus', 'both']}
    for t in test:
        pool = [m for m in t['muts'] if m['pub'][n_pub - 1]]   # patches that pass the public tests
        if not pool:
            continue
        sc = V.p(np.array([m['feat'] for m in pool]))[0]
        order = list(np.argsort(-sc))
        best = pool[order[0]]; bestconf = sc[order[0]]
        # baseline: ship the verifier's top public-passing patch
        res['baseline']['ship'] += 1; res['baseline']['correct'] += best['correct']
        # threshold: ship only if confident
        if bestconf > tau: res['threshold']['ship'] += 1; res['threshold']['correct'] += best['correct']
        # consensus: restrict to patches that behave like the majority, then verifier-top
        cons = consensus_ok(pool)
        if cons:
            cs = V.p(np.array([m['feat'] for m in cons]))[0]; cbest = cons[int(np.argmax(cs))]; cconf = cs.max()
            res['consensus']['ship'] += 1; res['consensus']['correct'] += cbest['correct']
            if cconf > tau: res['both']['ship'] += 1; res['both']['correct'] += cbest['correct']
    return res

if __name__ == '__main__':
    TAU = 0.6
    for n_pub in [1, 2]:
        agg = {k: {'ship': 0, 'correct': 0} for k in ['baseline', 'threshold', 'consensus', 'both']}
        for s in range(8):
            r = evaluate(s, n_pub, TAU)
            for k in agg:
                agg[k]['ship'] += r[k]['ship']; agg[k]['correct'] += r[k]['correct']
        tot = agg['baseline']['ship']
        print(f'\n=== {n_pub} public test(s); 8 folds, {tot} bugs where some patch passes public ===')
        print(f'{"policy":12s}{"ships on":>12s}{"precision (shipped & truly correct)":>38s}')
        for k in ['baseline', 'threshold', 'consensus', 'both']:
            sh = agg[k]['ship']; pr = agg[k]['correct'] / sh if sh else float('nan')
            print(f'{k:12s}{sh/tot:>11.0%}{pr:>38.0%}')
    print('\nthreshold tau = 0.6; "ships on" = coverage vs baseline; precision = of shipped patches, fraction truly correct')
