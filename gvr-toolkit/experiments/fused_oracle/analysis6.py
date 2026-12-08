"""Study 6 analysis against PREREG6.md hypotheses H1-H6.

Reads study6_rows.json (written by study3.py with PROBLEMS=problems6 OUT=study6).
"""
import json
from collections import defaultdict

from scipy.stats import beta, fisher_exact


def cp(k, n, a=0.05):
    if n == 0:
        return [None, None]
    lo = 0.0 if k == 0 else beta.ppf(a / 2, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a / 2, k + 1, n - k)
    return [float(lo), float(hi)]


def rate(k, n):
    return dict(k=k, n=n, rate=(k / n if n else None), ci=cp(k, n))


rows = json.load(open('study6_rows.json'))
wrong = [r for r in rows if r['error'] or not r['format_ok']]
right = [r for r in rows if not (r['error'] or not r['format_ok'])]
n_wrong = len(wrong)
enough = n_wrong >= 10


def caught(r, check):
    return r[check] is False


def caught_ref_free(r):
    return any(caught(r, c) for c in ('units', 'limits', 'majority'))


R = {'runs': sorted({r['run'] for r in rows}), 'answers': len(rows), 'wrong': n_wrong}
R['wrong_list'] = [
    dict(run=r['run'], pid=r['pid'], answer=r['answer'], max_rel_err=r['max_rel_err'],
         **{c: r[c] for c in ('units', 'limits', 'majority', 'examples', 'typical', 'full', 'symbolic')},
         shared_with=r['shared_with'])
    for r in wrong
]

R['detection'] = {c: rate(sum(caught(r, c) for r in wrong), n_wrong)
                  for c in ('units', 'limits', 'majority', 'examples', 'typical', 'full', 'symbolic')}
R['detection']['ref_free'] = rate(sum(caught_ref_free(r) for r in wrong), n_wrong)
R['false_alarm'] = {c: rate(sum(caught(r, c) for r in right), len(right))
                    for c in ('units', 'limits', 'majority', 'examples', 'typical', 'full', 'symbolic')}
R['false_alarm']['ref_free'] = rate(sum(caught_ref_free(r) for r in right), len(right))

H = {}
h1 = rate(n_wrong, len(rows))
H['H1'] = dict(**h1, thr='>=0.10', verdict='supported' if h1['rate'] >= 0.10 else 'not supported')


def hyp(stat, thr, ok):
    if not enough:
        return dict(**stat, thr=thr, verdict='untested (fewer than 10 wrong answers)')
    return dict(**stat, thr=thr, verdict='supported' if ok else 'not supported')


d = R['detection']
H['H2'] = hyp(d['units'], '<=0.30', d['units']['rate'] is not None and d['units']['rate'] <= 0.30)
H['H3'] = hyp(d['examples'], '>=0.90', d['examples']['rate'] is not None and d['examples']['rate'] >= 0.90)
fa = R['false_alarm']['ref_free']
H['H4'] = hyp(dict(catch=d['ref_free'], false_alarm=fa), 'catch>=0.70 and fa<=0.05',
              d['ref_free']['rate'] is not None and d['ref_free']['rate'] >= 0.70 and fa['rate'] <= 0.05)
sh = rate(sum(bool(r['shared_with']) for r in wrong), n_wrong)
H['H5'] = hyp(sh, '>=0.10', sh['rate'] is not None and sh['rate'] >= 0.10)

by = defaultdict(lambda: [0, 0])
for r in rows:
    by[r['model']][1] += 1
    by[r['model']][0] += bool(r['error'] or not r['format_ok'])
models = {m: rate(k, n) for m, (k, n) in by.items()}
h6 = models['haiku']['rate'] > models['sonnet']['rate'] and models['haiku']['rate'] > models['opus']['rate']
fisher = {}
for m in ('sonnet', 'opus'):
    t = [[by['haiku'][0], by['haiku'][1] - by['haiku'][0]], [by[m][0], by[m][1] - by[m][0]]]
    fisher[m] = float(fisher_exact(t, alternative='greater')[1])
H['H6'] = dict(models=models, fisher_one_sided_p=fisher, thr='haiku > sonnet and haiku > opus',
               verdict='supported' if h6 else 'not supported')
R['H'] = H
json.dump(R, open('study6_analysis.json', 'w'), indent=1)

print(f"{R['answers']} answers from {len(R['runs'])} runs; {n_wrong} wrong")
for w in R['wrong_list']:
    print(' ', w['run'], w['pid'], f"err={w['max_rel_err']:.3g}",
          {k: w[k] for k in ('units', 'limits', 'majority', 'examples', 'full')})
for h, v in H.items():
    print(h, v['verdict'])
print('H6 per-model:', {m: f"{v['k']}/{v['n']}" for m, v in models.items()}, 'Fisher p:', fisher)
print('false alarms on correct answers:',
      {c: f"{v['k']}/{v['n']}" for c, v in R['false_alarm'].items()})
