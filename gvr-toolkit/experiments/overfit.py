"""Overfitting defense, part 1: anchor tests (require >=2-3 real tests before accepting a
patch) and the measured precision/coverage frontier."""

# The central risk of self-healing software: a patch that passes the VISIBLE tests but is actually
# wrong. Each bug has a few public tests (the agent's oracle) and many hidden tests (true spec).
# Question: how often is the accepted patch actually correct, and does a verifier trained to know
# what real fixes look like ship fewer wrong patches than "accept the first one that goes green"?
import numpy as np
from code_patcher import TASKS, run_suite, MLP

def prep(seed):
    tasks=[]
    for t in TASKS:
        rng=np.random.default_rng(hash(t['name'])%9991 + seed)
        gens={'maxi':2,'mini':2,'is_even':1,'is_odd':1,'at_least':2,'below':2,'tri':1,'square':1,
              'avg':2,'both':2,'inc':1,'mod3':1,'ge0':1,'nonempty':1}
        k=gens[t['name']]
        def mk(r):
            if t['name']=='both': return (bool(r.integers(0,2)),bool(r.integers(0,2)))
            if t['name']=='nonempty': return (list(range(int(r.integers(0,5)))),)
            if t['name'] in ('tri','mod3'): return (int(r.integers(0,12)),)
            return tuple(int(r.integers(-9,10)) for _ in range(k))
        hidden=[mk(rng) for _ in range(24)]; pub=[mk(rng) for _ in range(8)]
        muts=[]
        for (msrc,feat,_) in t['mutants']:
            correct=run_suite(msrc,t['fname'],t['ref'],hidden)
            pub_ok=[run_suite(msrc,t['fname'],t['ref'],pub[:n]) for n in range(1,7)]
            muts.append((feat,correct,pub_ok))
        tasks.append(dict(name=t['name'],muts=muts))
    return tasks

def accept(task, order, n_public, require_pubpass=True):
    # walk patches in the given order, accept the first whose public tests (first n) all pass
    for i in order:
        feat,correct,pub_ok=task['muts'][i]
        if pub_ok[n_public-1]:
            return correct
    return None  # nothing passed public tests

def evaluate(seed, n_public):
    tasks=prep(seed); rng=np.random.default_rng(seed); perm=rng.permutation(len(tasks))
    test=[tasks[i] for i in perm[:5]]; train=[tasks[i] for i in perm[5:]]
    X=np.array([m[0] for t in train for m in t['muts']]); y=np.array([1.0 if m[1] else 0.0 for t in train for m in t['muts']])
    V=MLP(X.shape[1],seed); V.fit(X,y)
    out={'random':[], 'verifier_first':[], 'verifier_best':[]}
    for t in test:
        F=np.array([m[0] for m in t['muts']]); pr,_=V.p(F)
        rnd=list(rng.permutation(len(t['muts'])))
        vord=list(np.argsort(-pr))
        out['random'].append(accept(t,rnd,n_public))
        out['verifier_first'].append(accept(t,vord,n_public))
        # verifier_best: among all public-passing patches, take the highest verifier score
        pp=[i for i in range(len(t['muts'])) if t['muts'][i][2][n_public-1]]
        if pp:
            best=pp[int(np.argmax(pr[pp]))]; out['verifier_best'].append(t['muts'][best][1])
        else:
            out['verifier_best'].append(None)
    return out

if __name__=='__main__':
    print('Of the patches the agent ACCEPTS (passed the public tests), what fraction are TRULY correct')
    print('(pass the hidden spec)?  6 folds, held-out bugs.\n')
    print(f'{"public tests":>13s}{"accept-first (random)":>24s}{"accept-first (verifier)":>26s}{"verifier-best":>16s}')
    for n in [1,2,3,5]:
        agg={'random':[], 'verifier_first':[], 'verifier_best':[]}
        for s in range(6):
            o=evaluate(s,n)
            for k in agg: agg[k]+= [v for v in o[k] if v is not None]
        def rate(k): a=agg[k]; return f'{np.mean(a):.0%} (n={len(a)})'
        print(f'{n:>13d}{rate("random"):>24s}{rate("verifier_first"):>26s}{rate("verifier_best"):>16s}')
