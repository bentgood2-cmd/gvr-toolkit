"""Study 9: does a second extreme fix slow convergence, and at what cost? (see PREREG9.md, written first).

Usage: GVR_PATH=../.. python study9.py   -> study9_rows.json, study9_results.json
"""
import json
import math
import os
import random
import sys

sys.path.insert(0, os.environ.get('GVR_PATH', '../..'))
from gvr import Limit, Param, check_limits  # noqa: E402
from scipy.stats import beta  # noqa: E402

N, SEED = 1000, 9
EXPS = [-1.0, -0.5, 0.5, 1.0, 2.0]
LIM = [Limit('x', '0')]
RULES = {'single': {}, 'confirm': dict(confirm_eps=1e-12, shrink=0.5)}


def cp(k, n, a=0.05):
    if n == 0:
        return [None, None]
    lo = 0.0 if k == 0 else beta.ppf(a / 2, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a / 2, k + 1, n - k)
    return [float(lo), float(hi)]


def make(rng, family):
    lo = rng.uniform(0.01, 1)
    hi = lo * rng.uniform(2, 10)
    m = rng.randint(1, 3)
    ys = [f'y{i}' for i in range(m)]
    params = [Param('x', (lo, hi))] + [Param(y, (0.5, 5)) for y in ys]
    cL = rng.uniform(0.1, 10)
    ey = {y: rng.choice(EXPS) for y in ys}
    L = lambda p: cL * math.prod(p[y] ** e for y, e in ey.items())  # noqa: E731
    spec = dict(family=family, lo=lo, hi=hi, cL=cL, ey=ey)
    if family in ('slow', 'fast'):
        a = rng.choice(EXPS)
        s = rng.uniform(0.05, 1) if family == 'slow' else rng.uniform(1, 3)
        while True:
            c = rng.uniform(-0.9, 3)
            if abs(c) >= 0.1:
                break
        f = lambda p: L(p) * p['x'] ** a * (1 + c * (p['x'] / hi) ** s)  # noqa: E731
        lead = lambda p: L(p) * p['x'] ** a  # noqa: E731
        spec.update(a=a, s=s, c=c)
    else:
        c = rng.uniform(0.1, 3)
        f = lambda p: L(p) * (math.log(hi / p['x']) + c)  # noqa: E731
        lead = lambda p: L(p) * math.log(hi / p['x'])  # noqa: E731
        spec.update(c=c)
    while True:
        k = rng.uniform(0.8, 1.25)
        if abs(k - 1) >= 0.01:
            break
    cands = {'correct': f, 'constant': (lambda p: k * f(p))}
    spec['k'] = k
    if family in ('slow', 'fast'):
        d = rng.uniform(0.02, 0.3) * rng.choice([-1, 1])
        cands['exponent'] = lambda p: f(p) * (p['x'] / hi) ** d
        spec['d'] = d
    return params, lead, cands, spec


def main():
    rng = random.Random(SEED)
    rows = []
    for family in ('slow', 'fast', 'log'):
        for i in range(N):
            params, lead, cands, spec = make(rng, family)
            for kind, fn in cands.items():
                row = dict(spec, idx=i, kind=kind)
                for rule, kw in RULES.items():
                    rep = check_limits(fn, {'x->0': lead}, params, limits=LIM, **kw)
                    row[rule] = 'skipped' if rep.skipped else ('flag' if rep.failed else 'pass')
                rows.append(row)
    json.dump(rows, open('study9_rows.json', 'w'))
    analyse(rows)


def analyse(rows=None):
    rows = rows if rows is not None else json.load(open('study9_rows.json'))

    def sel(fam, kind):
        return [r for r in rows if r['family'] in fam and r['kind'] == kind]

    def flags(rs, rule):
        return sum(r[rule] == 'flag' for r in rs)

    def rate(k, n):
        return dict(k=k, n=n, rate=k / n if n else None, ci=cp(k, n))
    R = {'skipped': sum(r['single'] == 'skipped' or r['confirm'] == 'skipped' for r in rows), 'cells': {}}
    for fam in ('slow', 'fast', 'log'):
        for kind in ('correct', 'constant', 'exponent'):
            rs = sel([fam], kind)
            if rs:
                R['cells'][f'{fam}/{kind}'] = {rule: rate(flags(rs, rule), len(rs)) for rule in RULES}

    def retained(rs):
        caught = [r for r in rs if r['single'] == 'flag']
        return rate(sum(r['confirm'] == 'flag' for r in caught), len(caught))
    H = {}
    s1, c1 = flags(sel(['slow'], 'correct'), 'single'), flags(sel(['slow'], 'correct'), 'confirm')
    n_slow = len(sel(['slow'], 'correct'))
    H['H1'] = dict(single=rate(s1, n_slow), confirm=rate(c1, n_slow), thr='confirm <= 0.5 * single',
                   verdict='supported' if c1 <= 0.5 * s1 else 'not supported')
    fast = sel(['fast'], 'correct')
    fs, fc = flags(fast, 'single'), flags(fast, 'confirm')
    H['H2'] = dict(single=rate(fs, len(fast)), confirm=rate(fc, len(fast)), thr='both <= 0.01',
                   verdict='supported' if max(fs, fc) <= 0.01 * len(fast) else 'not supported')
    H['H3'] = dict(**retained(sel(['slow', 'fast', 'log'], 'constant')), thr='>= 0.95')
    H['H3']['verdict'] = 'supported' if H['H3']['rate'] >= 0.95 else 'not supported'
    H['H4'] = dict(**retained(sel(['slow', 'fast'], 'exponent')), thr='>= 0.99')
    H['H4']['verdict'] = 'supported' if H['H4']['rate'] >= 0.99 else 'not supported'
    ls, lc = flags(sel(['log'], 'correct'), 'single'), flags(sel(['log'], 'correct'), 'confirm')
    removed = (ls - lc) / ls if ls else None
    H['H5'] = dict(single=ls, confirm=lc, removed=rate(ls - lc, ls), thr='removed < 0.25',
                   verdict='supported' if removed is not None and removed < 0.25 else 'not supported')
    # (audit) intervals were pre-registered for every rate; H5 and H6 now carry them, H1 carries both rates
    sc = retained(sel(['slow'], 'constant'))
    lost = 1 - sc['rate'] if sc['rate'] is not None else None
    H['H6'] = dict(lost=rate(sc['n'] - sc['k'], sc['n']), caught_by_single=sc['n'], kept=sc['k'], thr='lost >= 0.05',
                   verdict='supported' if lost is not None and lost >= 0.05 else 'not supported')
    R['H'] = H
    # descriptive: where the masked constant errors are (small |k-1|, large |c|, small s)
    masked = [r for r in sel(['slow'], 'constant') if r['single'] == 'flag' and r['confirm'] == 'pass']
    R['masked_examples'] = [dict(k=r['k'], c=r['c'], s=r['s'], a=r['a']) for r in masked[:15]]
    R['masked_abs_k_minus_1_max'] = max((abs(r['k'] - 1) for r in masked), default=None)
    json.dump(R, open('study9_results.json', 'w'), indent=1)
    for cell, v in R['cells'].items():
        print(f"{cell:16s}", {rule: f"{x['k']}/{x['n']}" for rule, x in v.items()})
    for h, v in H.items():
        print(h, v['verdict'], {k: (round(x, 4) if isinstance(x, float) else x) for k, x in v.items()
                                if k not in ('verdict',)})
    print('skipped', R['skipped'], 'masked max |k-1|', R['masked_abs_k_minus_1_max'])


if __name__ == '__main__':
    analyse() if 'analyse' in sys.argv else main()
