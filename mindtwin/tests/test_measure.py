"""Whole measuring step on questions the tiny model gets 'right'. Usage: test_measure.py ENGINE MODEL.gguf"""
import importlib.machinery, importlib.util, json, os, re, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
l = importlib.machinery.SourceFileLoader('tb', ROOT + '/testbed'); tb = importlib.util.module_from_spec(importlib.util.spec_from_loader('tb', l)); l.exec_module(tb)
Q = [q for q in json.load(open(ROOT + '/questions.json')) if q['group'] == 'animals']; e = tb.Engine(sys.argv[1], sys.argv[2], 2)
W = sorted({q['bridge'] for q in Q}); ids = dict(zip(W, e.forms(W))); keep = []
for q in Q:                                  # rename each answer to whatever the model really writes
    h, t = tb.STYLES['examples']; r = e.ask('probe', cmd='probe', q=q['two_hop'], head=h, tail=t, want='zz', track=[], runs=[])
    m = re.match(r'[^A-Za-z0-9]*([A-Za-z0-9]+)(?![^\x00-\x7f])', r['said'])
    if m: q['answer'] = m.group(1); keep.append(q)
todo = tb.plan(keep, ids); assert len(todo) >= 5, len(todo)
rows = {q['id']: json.loads(json.dumps(tb.measure(e, q, d, ids, 'examples'))) for q, d in todo}
used = [q for q, _ in todo]; P, why, ok, curve = tb.analyse(used, rows); n = {p['id']: p for p in P}
r = rows[used[0]['id']]
assert ok and len(ok) == len(used) and not why, (why, len(ok))
assert all(len(x['two']['decoy_drops']) == 4 and x['two']['drop'] is not None and len(x['read']) == 5 and x['two']['p'] > 0 for x in rows.values())
assert n['I1']['k'] == n['I1']['n'] == len(used) == n['I2']['k'] and n['P1']['n'] == n['P2']['n'] == len(used), {k: (p['k'], p['n']) for k, p in n.items()}
assert all(m[-1][1] for x in rows.values() if x['two']['pieces'] == 1 for m in [x['mirror']]) and len(curve) == len(e.info['layers']) and curve[0][1] is not None
with tempfile.TemporaryDirectory() as t: tb.write_report(t, 'dev', used, {'model': 'tiny'}, rows)
e.p.kill(); print('ALL PASS')
