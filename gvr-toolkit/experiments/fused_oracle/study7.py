"""Study 7: which limits catch a dropped term? (see PREREG7.md, written before this ran).

Usage: python study7.py   -> writes study7_rows.json, study7_results.json
"""
import importlib
import itertools
import json
import math
import os
import random
from math import comb

os.environ.setdefault('PROBLEMS', 'problems3')
import study3 as H  # dims, merge_logs, lam, rel, DimError, Undecidable  # noqa: E402
import sympy as sp  # noqa: E402
from scipy.stats import beta, binomtest  # noqa: E402

TOL_GT, TOL_LIM, DRAWS = 5e-3, 1e-3, 5
STUDIES = {'S3': 'problems3', 'S4': 'problems4', 'S6': 'problems6'}
ROWS = {'S3': 'study3_rows.json', 'S4': 'study4_rows.json', 'S6': 'study6_rows.json'}


def cp(k, n, a=0.05):
    if n == 0:
        return [None, None]
    lo = 0.0 if k == 0 else beta.ppf(a / 2, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a / 2, k + 1, n - k)
    return [float(lo), float(hi)]


def load():
    out = []
    for tag, modname in STUDIES.items():
        m = importlib.import_module(modname)
        for p in m.P:
            out.append(dict(study=tag, pid=p[0], key=f'{tag}:{p[0]}', syms=p[2], names=list(p[2]),
                            ref=m.parse(p[3], p[2]), cons=p[4], limits=p[5], parse=m.parse))
    return out


def ok_cons(pr, vals):
    return pr['cons'] is None or eval(pr['cons'], {'math': math}, dict(vals))


def typical(pr, rng):
    return {s: rng.uniform(*pr['syms'][s][2]) for s in pr['names']}


def ground_truth(pr):
    rng = random.Random(1000 + int(pr['pid'][1:]))
    pts = []
    while len(pts) < 2000:
        v = {s: rng.uniform(*pr['syms'][s][3]) for s in pr['names']}
        if ok_cons(pr, v):
            pts.append(v)
    return pts


# ---------- errors: term omission ----------
def term_omissions(expr):
    """One mutant per term of each sum, dropping it from that one occurrence only (audit fix: xreplace
    dropped it from every identical copy of the sum)."""
    seen = {}

    def rec(node, rebuild):
        if isinstance(node, sp.Add):
            for i in range(len(node.args)):
                m = rebuild(sp.Add(*(node.args[:i] + node.args[i + 1:])))
                if m != expr:
                    seen.setdefault(sp.srepr(m), (m, str(node.args[i])))
        for j, a in enumerate(node.args):
            rec(a, lambda new, j=j, node=node, rebuild=rebuild:
                rebuild(node.func(*(node.args[:j] + (new,) + node.args[j + 1:]))))
    rec(expr, lambda new: new)
    return list(seen.values())


def is_error(pr, fr, fm, gt):
    undefined = False
    for v in gt:
        r = fr(v)
        if r in (None, 0):
            continue
        a = fm(v)
        if a is None:
            undefined = True
            return True, undefined
        if H.rel(a, r) > TOL_GT:
            return True, undefined
    return False, undefined


# ---------- limits ----------
def extreme_value(pr, par, target, v):
    if target == 0:
        return (pr['syms'][par][2][0] or 1.0) * 1e-7
    if target == 'oo':
        return pr['syms'][par][3][1] * 1e7
    if isinstance(target, (int, float)):
        return target * (1 + 1e-7)
    return float(H.lam(pr['parse'](target, pr['names']), pr['names'])(v))


def build_limit(pr, fr, par, target, seed):
    """Draw up to DRAWS points with par at its extreme that satisfy the constraint and where the
    reference is defined. Returns list of (point, ref value, base point ref) or None if skipped."""
    rng = random.Random(seed)
    pts = []
    for _ in range(400):
        if len(pts) == DRAWS:
            break
        base = typical(pr, rng)
        if not ok_cons(pr, base):
            continue
        v = dict(base)
        try:
            v[par] = extreme_value(pr, par, target, v)
        except Exception:
            continue
        if not ok_cons(pr, v) and target not in (0, 'oo'):
            # a stated target on a strict constraint boundary is approached from inside (audit fix)
            x0 = v[par]
            for f in (1 - 1e-7, 1 + 1e-7):
                v[par] = x0 * f
                if ok_cons(pr, v):
                    break
        if not ok_cons(pr, v):
            continue
        r = fr(v)
        if r is None:
            continue
        pts.append((v, r, base))
    return pts or None


def limit_passes(fa, pts):
    for v, r, base in pts:
        a = fa(v)
        if a is None:
            return False
        if r == 0:
            b = fa(base)
            if b is None or abs(a) > TOL_LIM * abs(b):
                return False
        elif abs(a / r - 1) > TOL_LIM:
            return False
    return True


def strategies(pr, fr):
    """Return dict strategy -> list of (label, pts)."""
    S = {'S1': [], 'S2': [], 'S3': []}
    for j, (par, target, _expected) in enumerate(pr['limits'] or []):
        pts = build_limit(pr, fr, par, target, seed=7 + j)
        if pts:
            S['S1'].append((f'{par}->{target}', pts))
    for j, par in enumerate(pr['names']):
        pts = build_limit(pr, fr, par, 0, seed=101 + j)
        if pts:
            S['S2'].append((f'{par}->0', pts))
            S['S3'].append((f'{par}->0', pts))
        if pr['syms'][par][1] != H.DIMLESS:
            pts = build_limit(pr, fr, par, 'oo', seed=201 + j)
            if pts:
                S['S3'].append((f'{par}->oo', pts))
    return S


def units_catch(pr, expr):
    D = {s: pr['syms'][s][1] for s in pr['names']}
    if expr == 0:
        return False, 'identically zero: no dimension to compare (audit fix)'
    try:
        return H.dims(H.merge_logs(expr), D) != H.dims(pr['ref'], D), ''
    except H.DimError as e:
        return True, str(e)
    except H.Undecidable as e:
        return False, 'undecidable: ' + str(e)


def score(pr, fr, S, expr):
    fa = H.lam(expr, pr['names'])
    caught_by = {s: [lab for lab, pts in S[s] if not limit_passes(fa, pts)] for s in S}
    return fa, caught_by


def main():
    probs = load()
    rows, cand_rows, costs = [], [], {}
    n_undef = 0
    for pr in probs:
        fr = H.lam(pr['ref'], pr['names'])
        S = strategies(pr, fr)
        costs[pr['key']] = {s: len(S[s]) for s in S} | {'S1_stated': len(pr['limits'] or [])}
        gt = ground_truth(pr)
        for m, dropped in term_omissions(pr['ref']):
            fm = H.lam(m, pr['names'])
            err, undef = is_error(pr, fr, fm, gt)
            if not err:
                continue
            n_undef += undef
            _, caught_by = score(pr, fr, S, m)
            u, unote = units_catch(pr, m)
            pool = [lab for lab, _ in S['S3']]
            k = len(S['S1'])
            c = len(caught_by['S3'])
            n = len(pool)
            rand_k = None
            if pr['limits'] and k:
                kk = min(k, n)
                rand_k = 1 - comb(n - c, kk) / comb(n, kk) if n else 0.0
            rows.append(dict(key=pr['key'], study=pr['study'], mutant=str(m), dropped=dropped,
                             undefined_somewhere=undef, units=u, units_note=unote,
                             has_stated=bool(pr['limits']),
                             S1=bool(caught_by['S1']), S2=bool(caught_by['S2']), S3=bool(caught_by['S3']),
                             S1_n=len(S['S1']), S3_n=n, rand_k=rand_k, caught_by=caught_by))
        # correct and wrong model answers from Studies 3, 4, 6
        for r in json.load(open(ROWS[pr['study']])):
            if r['pid'] != pr['pid'] or not r['format_ok']:
                continue
            expr = pr['parse'](r['answer'], pr['syms'])
            _, caught_by = score(pr, fr, S, expr)
            cand_rows.append(dict(key=pr['key'], run=r['run'], model=r['model'], answer=r['answer'],
                                  wrong=bool(r['error']), has_stated=bool(pr['limits']),
                                  S1=bool(caught_by['S1']), S2=bool(caught_by['S2']),
                                  S3=bool(caught_by['S3']), caught_by=caught_by))
        print(pr['key'], 'limits', costs[pr['key']], 'mutants so far', len(rows), flush=True)
    json.dump(dict(mutants=rows, candidates=cand_rows, costs=costs, undefined_mutants=n_undef),
              open('study7_rows.json', 'w'), indent=1)
    analyse()


def rate(k, n):
    return dict(k=k, n=n, rate=k / n if n else None, ci=cp(k, n))


def boot(rows, fn, B=2000, seed=11):
    by = {}
    for r in rows:
        by.setdefault(r['key'], []).append(r)
    keys = sorted(by)
    rng = random.Random(seed)
    vals = []
    for _ in range(B):
        sample = [r for k in (rng.choice(keys) for _ in keys) for r in by[k]]
        vals.append(fn(sample))
    vals.sort()
    return [vals[int(0.025 * B)], vals[int(0.975 * B) - 1]]


def analyse():
    D = json.load(open('study7_rows.json'))
    M, C = D['mutants'], D['candidates']
    R = {'mutants': len(M), 'problems_with_mutants': len({r['key'] for r in M}),
         'undefined_mutants': D['undefined_mutants'],
         'by_study': {s: sum(r['study'] == s for r in M) for s in STUDIES}}
    R['units'] = rate(sum(r['units'] for r in M), len(M))
    R['units_undecidable'] = sum(r['units_note'].startswith('undecidable') for r in M)
    for s in ('S2', 'S3'):
        R[s] = rate(sum(r[s] for r in M), len(M))
    MS = [r for r in M if r['has_stated']]
    R['stated_subset'] = {'mutants': len(MS), 'problems': len({r['key'] for r in MS})}
    for s in ('S1', 'S2', 'S3'):
        R['stated_subset'][s] = rate(sum(r[s] for r in MS), len(MS))
    rk = [r['rand_k'] for r in MS if r['rand_k'] is not None]
    R['stated_subset']['random_k_mean'] = sum(rk) / len(rk) if rk else None
    R['stated_subset']['S1_problems_with_no_usable_limit'] = len({r['key'] for r in MS if r['S1_n'] == 0})

    b = sum(r['S3'] and not r['S1'] for r in MS)
    c = sum(r['S1'] and not r['S3'] for r in MS)
    p = binomtest(b, b + c, 0.5, alternative='greater').pvalue if b + c else 1.0
    d = lambda rs, x, y: (sum(r[x] for r in rs) - sum(r[y] for r in rs)) / len(rs)
    H = {}
    H['H1'] = dict(**R['units'], thr='<=0.05', verdict='supported' if R['units']['rate'] <= 0.05 else 'not supported')
    H['H2'] = dict(S3_only=b, S1_only=c, p=p, diff=d(MS, 'S3', 'S1'), ci=boot(MS, lambda rs: d(rs, 'S3', 'S1')),
                   verdict='supported' if p < 0.05 and b > c else 'not supported')
    MSk = [r for r in MS if r['rand_k'] is not None]
    s1k = sum(r['S1'] for r in MSk) / len(MSk)
    rkm = sum(r['rand_k'] for r in MSk) / len(MSk)
    H['H3'] = dict(S1=s1k, random_k=rkm, n=len(MSk),
                   ci=boot(MSk, lambda rs: sum(r['S1'] - r['rand_k'] for r in rs) / len(rs)),
                   verdict='supported' if s1k < rkm else 'not supported')
    H['H4'] = dict(**R['S3'], thr='>=0.90', verdict='supported' if R['S3']['rate'] >= 0.90 else 'not supported')
    right = [r for r in C if not r['wrong']]
    fa = rate(sum(r['S3'] for r in right), len(right))
    H['H5'] = dict(**fa, thr='<=0.02', verdict='supported' if fa['rate'] <= 0.02 else 'not supported',
                   S1=rate(sum(r['S1'] for r in right), len(right)),
                   S2=rate(sum(r['S2'] for r in right), len(right)),
                   alarms=[dict(key=r['key'], run=r['run'], answer=r['answer'], by=r['caught_by']['S3'])
                           for r in right if r['S3']])
    gain = d(M, 'S3', 'S2')
    H['H6'] = dict(gain=gain, ci=boot(M, lambda rs: d(rs, 'S3', 'S2')), thr='>=0.05',
                   verdict='supported' if gain >= 0.05 else 'not supported')
    R['H'] = H
    wrong = [r for r in C if r['wrong']]
    R['real_errors'] = [dict(key=r['key'], run=r['run'], S1=r['S1'], S2=r['S2'], S3=r['S3'],
                             caught_by=r['caught_by']) for r in wrong]
    cost = D['costs']
    R['mean_limits_per_problem'] = {s: sum(v[s] for v in cost.values()) / len(cost) for s in ('S1', 'S2', 'S3')}
    R['mean_limits_stated_problems'] = {
        s: sum(v[s] for v in cost.values() if v['S1_stated']) / sum(1 for v in cost.values() if v['S1_stated'])
        for s in ('S1', 'S2', 'S3')}
    R['S1_skipped_limits'] = sum(v['S1_stated'] - v['S1'] for v in cost.values())
    json.dump(R, open('study7_results.json', 'w'), indent=1)
    print(json.dumps({k: v for k, v in R.items() if k not in ('real_errors',)}, indent=1, default=str)[:6000])
    print('real errors:', [(r['key'], r['run'], r['S1'], r['S2'], r['S3']) for r in R['real_errors']])


if __name__ == '__main__':
    import sys
    analyse() if 'analyse' in sys.argv else main()
