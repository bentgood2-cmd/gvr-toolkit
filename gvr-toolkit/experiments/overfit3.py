"""Overfitting defense, part 3: combining anchor tests and consensus, with the
abstain-and-escalate option when confidence is low."""

# A strange loop for overfitting. In reality you have NO true-correctness labels, only the public
# tests. So the patches that pass them must generate their own correctness signal: each runs on
# fresh inputs, they vote on the right behaviour, the vote sets each patch's credibility, and the
# credibility re-weights the vote -- iterated to a fixed point. Accept the patch most in consensus.
# GROUNDING CAVEAT (the lesson of this whole project): a self-referential loop with no external
# anchor endorses the majority even when the majority is wrong. So we also measure WHEN it fails.
import numpy as np
from code_patcher import TASKS

SAFE = {'len': len, 'abs': abs, 'range': range, 'sum': sum}
def make(msrc, fn):
    ns = {}
    try: exec(msrc, dict(SAFE), ns); return ns[fn]
    except Exception: return None
def out(f, a):
    try: return f(*a)
    except Exception: return 'ERR'
GEN = {'maxi':2,'mini':2,'is_even':1,'is_odd':1,'at_least':2,'below':2,'tri':1,'square':1,'avg':2,'both':2,'inc':1,'mod3':1,'ge0':1,'nonempty':1}
def inp(name, r):
    if name == 'both': return (bool(r.integers(0,2)), bool(r.integers(0,2)))
    if name == 'nonempty': return (list(range(int(r.integers(0,5)))),)
    if name in ('tri','mod3'): return (int(r.integers(0,12)),)
    return tuple(int(r.integers(-9,10)) for _ in range(GEN[name]))

def pools(seed, n_pub):
    out_pools = []
    for t in TASKS:
        r = np.random.default_rng(hash(t['name']) % 9991 + seed)
        hidden = [inp(t['name'], r) for _ in range(24)]; pub = [inp(t['name'], r) for _ in range(6)]; fresh = [inp(t['name'], r) for _ in range(16)]
        pool = []
        for (msrc, _, _) in t['mutants']:
            f = make(msrc, t['fname'])
            if f is None: continue
            if not all(out(f, a) == t['ref'](*a) for a in pub[:n_pub]): continue      # must pass public
            correct = all(out(f, a) == t['ref'](*a) for a in hidden)                  # (eval only)
            pool.append(dict(correct=correct, fresh=tuple(out(f, a) for a in fresh)))
        if pool: out_pools.append(pool)
    return out_pools

def strange_loop(pool, gamma=5, iters=12):
    n = len(pool); K = len(pool[0]['fresh']); w = np.ones(n)
    agree = np.ones(n)
    for _ in range(iters):
        maj = []
        for k in range(K):
            tally = {}
            for i, m in enumerate(pool): tally[m['fresh'][k]] = tally.get(m['fresh'][k], 0) + w[i]
            maj.append(max(tally, key=tally.get))
        agree = np.array([np.mean([pool[i]['fresh'][k] == maj[k] for k in range(K)]) for i in range(n)])
        w = agree ** gamma + 1e-9
    return agree

def frac_correct(pool): return np.mean([m['correct'] for m in pool])

if __name__ == '__main__':
    for n_pub in [1, 2]:
        base, one, loop, lab_cov, lab_prec = [], [], [], [], []
        for s in range(10):
            for pool in pools(s, n_pub):
                base.append(frac_correct(pool))                      # expected precision of random public-passing patch
                ag1 = strange_loop(pool, iters=1); one.append(pool[int(np.argmax(ag1))]['correct'])
                ag = strange_loop(pool); loop.append(pool[int(np.argmax(ag))]['correct'])
                if ag.max() >= 0.999:                                # abstain unless a unanimous consensus patch exists
                    lab_cov.append(1); lab_prec.append(pool[int(np.argmax(ag))]['correct'])
                else:
                    lab_cov.append(0)
        print(f'\n=== {n_pub} public test(s); {len(base)} bugs with >=1 public-passing patch ===')
        print(f'  random public-passing patch        : precision {np.mean(base):.0%}')
        print(f'  one-shot consensus (uniform votes) : precision {np.mean(one):.0%}')
        print(f'  strange-loop consensus (iterated)  : precision {np.mean(loop):.0%}')
        cov = np.mean(lab_cov); pr = np.mean([p for p in lab_prec]) if lab_prec else float("nan")
        print(f'  strange-loop + abstain if not unanimous : ships on {cov:.0%}, precision {pr:.0%}')

    # ---- the grounding failure, shown on purpose ----
    print('\n=== grounding check: when do the patches agree on a WRONG answer? ===')
    # a bug where many public-passing patches share the SAME overfit, outvoting the lone correct fix
    r = np.random.default_rng(0)
    def mkpool(n_correct, n_overfit):
        # correct patches behave like the true spec on fresh inputs; overfit patches share one wrong behaviour
        true_beh = tuple(int(x) for x in r.integers(0, 5, 10))
        wrong_beh = tuple((v + 1) for v in true_beh)
        return [dict(correct=True, fresh=true_beh) for _ in range(n_correct)] + \
               [dict(correct=False, fresh=wrong_beh) for _ in range(n_overfit)]
    for nc, no in [(5, 2), (3, 3), (2, 5)]:
        pool = mkpool(nc, no); ag = strange_loop(pool)
        picked = pool[int(np.argmax(ag))]['correct']
        print(f'  {nc} correct vs {no} agreeing-overfit patches -> loop ships {"CORRECT" if picked else "WRONG (confidently)"}')
    print('\nThe loop is only as good as the crowd: it endorses the plurality behaviour. It heals overfitting')
    print('when correct patches outnumber any single shared overfit, and amplifies it when they do not.')
