"""Checks that gvr.limits (0.5.0) reproduces Study 7: run from this folder with PYTHONPATH=. python validate_gvr_limits.py"""
import json, math, sys
sys.path.insert(0, '../..')
import study7 as S7
import study3 as H
from gvr import Param, check_limits, mechanical_limits
probs = {p['key']: p for p in S7.load()}
D = json.load(open('study7_rows.json'))
def params(pr):
    return [Param(s, pr['syms'][s][2], pr['syms'][s][3], pr['syms'][s][1] == H.DIMLESS) for s in pr['names']]
def cons(pr):
    return None if pr['cons'] is None else (lambda p: eval(pr['cons'], {'math': math}, dict(p)))
cache = {}
def fns(key):
    if key not in cache:
        pr = probs[key]; cache[key] = (H.lam(pr['ref'], pr['names']), params(pr), cons(pr))
    return cache[key]
agree = dis = 0; caught = 0
for r in D['mutants']:
    pr = probs[r['key']]; fr, P, c = fns(r['key'])
    fm = H.lam(pr['parse'](r['mutant'], pr['syms']), pr['names'])
    ok = check_limits(fm, fr, P, constraint=c).ok
    caught += not ok
    if (not ok) == r['S2']: agree += 1
    else: dis += 1
print(f'mutants: gvr caught {caught}/{len(D["mutants"])}; agrees with study7 zeros on {agree}, differs on {dis}')
fa = 0; n = 0
for r in D['candidates']:
    if r['wrong']: continue
    pr = probs[r['key']]; fr, P, c = fns(r['key'])
    fa += not check_limits(H.lam(pr['parse'](r['answer'], pr['syms']), pr['names']), fr, P, constraint=c).ok; n += 1
print(f'false alarms on correct answers: {fa}/{n}')
real = [r for r in D['candidates'] if r['wrong']]
print('real errors caught:', sum(not check_limits(H.lam(probs[r['key']]['parse'](r['answer'], probs[r['key']]['syms']), probs[r['key']]['names']), fns(r['key'])[0], fns(r['key'])[1], constraint=fns(r['key'])[2]).ok for r in real), 'of', len(real))
