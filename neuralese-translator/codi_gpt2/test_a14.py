"""Regression: on dev problems 200-219, audit14 rows equal audit11 rows for correctly answered problems, and incorrect ones are translated."""
import gpt2_shim, json
import audit11 as U, audit14 as Q, codi_model as C
M = C.load(); sp = json.load(open('/home/claude/codi_real/splits.json')); ids = sp['dev'][200:220]
a = U.audit11(M, ids, '/tmp/t11.json'); b = Q.audit14(M, ids, '/tmp/t14.json')
a = json.load(open('/tmp/t11.json')); b = json.load(open('/tmp/t14.json'))
for x, y in zip(a, b):
    if x['correct']: assert x == y, x['problem']
assert any(not y['correct'] and y['values'] for y in b)
print('correct rows identical:', sum(x['correct'] for x in a), '; incorrect rows translated:', sum((not y['correct']) and bool(y['values']) for y in b))
print('ALL PASS')
