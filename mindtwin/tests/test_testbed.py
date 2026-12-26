"""Does the analysis reach the right verdict when the truth is known? Usage: test_testbed.py [ENGINE MODEL.gguf]"""
import importlib.machinery, importlib.util, json, os, random, shutil, subprocess, sys, tempfile, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
l = importlib.machinery.SourceFileLoader('tb', ROOT + '/testbed'); tb = importlib.util.module_from_spec(importlib.util.spec_from_loader('tb', l)); l.exec_module(tb)
bad = 0
def check(n, ok, info=''):
    global bad; bad += not ok; print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else f'   {info}'))
Q = json.load(open(ROOT + '/questions.json')); conf = [q for q in Q if q['split'] == 'confirm']
def world(seed, present=0, used=0, similar=0, broken=False, alarms=.04, mirror=.9, items=conf):
    """A simulated model. present: bridge is readable; used: answer depends on it; similar: erasing it hurts any use of the answer word."""
    g = random.Random(seed); rows = {}; ids = {w: [1] for q in items for w in (q['bridge'], q['answer'])}
    base = {q['id']: g.gauss(0, 3) for q in items}                       # words differ in how loud they are; that must not matter
    for q, dec in tb.plan(items, ids):
        n = lambda m=0: m + g.gauss(0, 1)
        rows[q['id']] = {'bridge_ids': [1], 'read': {q['id']: [n(base[q['id']] + present) for _ in range(8)], **{d['id']: [n(base[d['id']]) for _ in range(8)] for d in dec}},
            'two': {'right': g.random() < .85, 'said': 'x', 'said_after': 'y', 'p': .5, 'pieces': 1, 'lens_kl': 1 if broken else 1e-4, 'sham_kl': 1e-5, 'drop': n(used + similar), 'decoy_drops': [n() for _ in dec]},
            'one': {'right': True, 'drop': n(4), 'decoy_drop': n()}, 'copy': {'right': True, 'drop': n(similar)}, 'false_alarms': [g.random() < alarms for _ in range(2)],
            'mirror': [[k, k == 23 or k > 13 and g.random() < mirror] for k in range(1, 24, 2)], 'cold_right': False}
    return rows
def rate(pid, want, **k): return sum({p['id']: p['verdict'] for p in tb.analyse(conf, world(s, **k))[0]}[pid] == want for s in range(200)) / 200
S, C, U = 'SUPPORTED', 'CONTRADICTED', 'UNDECIDED'
for pid, k in (('P1', dict(present=4)), ('P2', dict(used=4)), ('P3', dict(used=4)), ('P4', dict(alarms=.02)), ('P5', dict(mirror=.9))): check(f'{pid}: real effect is found', rate(pid, S, **k) > .9, rate(pid, S, **k))
for pid in ('P1', 'P2', 'P3'): check(f'{pid}: no effect, false claims stay under 5%', rate(pid, S) < .05, rate(pid, S))
check('P3: mere word similarity is not mistaken for use', rate('P3', S, similar=4) < .05 and rate('P2', S, similar=4) > .9)
check('P4: a noisy instrument is caught', rate('P4', C, alarms=.3) > .9); check('I1: a broken lens is caught', rate('I1', C, broken=True) == 1)
check('Wilson interval matches published value (81/263)', [round(x, 4) for x in tb.wilson(81, 263)] == [0.2553, 0.3662], tb.wilson(81, 263))
check('no data gives no claim', all(p['verdict'] == U for p in tb.analyse(conf, {})[0]))
P = tb.plan(conf, {w: [1] for q in conf for w in (q['bridge'], q['answer'])})
check('decoys: four, same group, never the question itself', all(len({x['id'] for x in d} - {q['id']}) == 4 and {x['group'] for x in d} == {q['group']} for q, d in P))
class Fake:                                                              # answers properly only when shown examples
    def ask(s, kind, head, want, **k): return {'right': bool(head), 'said': want if head else '**'}
ids = {q['bridge']: [7] for q in conf}; b = tb.tune(Fake(), tb.plan(conf, ids))
check('tuning picks the style that works', b[0] == 'examples' and b[1] == 1 and b[2][0]['right'] == 0, b[:2])
check('worked examples give nothing away', not any(w.lower() in tb.EXAMPLES.lower().replace('?', ' ').split() for q in Q for w in (q['bridge'], q['answer'])))
with tempfile.TemporaryDirectory() as t:
    e = world(1, present=4, used=4); print('report:', bool(tb.write_report(t, 'confirm', conf, {'model': 'sim'}, e)) and os.path.getsize(t + '/report-confirm.html')); shutil.copy(t + '/report-confirm.html', '/tmp/rep.html')
if len(sys.argv) > 2:                                                    # the whole program, on a real engine
    with tempfile.TemporaryDirectory() as t:
        pkg, home = t + '/pkg', t + '/home'; shutil.copytree(ROOT, pkg, ignore=shutil.ignore_patterns('build', 'llama.cpp')); os.mkdir(home)
        def run(w, extra=('--any-accuracy',), **k): return subprocess.run([sys.executable, pkg + '/testbed', w, '--home', home, '--engine', sys.argv[1], '--model', sys.argv[2], '--threads', '2'] + list(extra), capture_output=True, text=True, **k)
        r = run('dev', extra=()); check('dev stops if the model cannot answer', r.returncode and 'too few to study' in r.stderr and 'missed:' in r.stdout and not os.path.exists(home + '/results/dev.jsonl'), r.stdout + r.stderr)
        r = run('confirm'); check('confirm refuses before dev', r.returncode and 'dev' in r.stderr, r.stderr)
        f = home + '/results/dev.jsonl'
        p = subprocess.Popen([sys.executable, pkg + '/testbed', 'dev', '--home', home, '--engine', sys.argv[1], '--model', sys.argv[2], '--threads', '2', '--any-accuracy'], stdout=-3)
        while not os.path.exists(f) or sum(1 for _ in open(f)) < 14: time.sleep(.005)
        p.kill(); p.wait(); n = sum(1 for _ in open(f)); open(f, 'a').write('{"id": "elem')   # killed mid-write
        r = run('dev'); check(f'dev resumes after being killed ({n} lines saved) and finishes', n < 23 and r.returncode == 0 and 'min left' in r.stdout, r.stdout[-1500:] + r.stderr)
        h, rows = tb.read_rows(f); check('every dev question accounted for once', len(rows) == sum(q['split'] == 'dev' for q in Q) and h['complete'], len(rows))
        good = open(f).read(); open(f, 'w').write(good.replace('"manifest": "', '"manifest": "0')); r = run('confirm'); check('confirm refuses a dev run from another version', r.returncode and 'different model or version' in r.stderr, r.stderr); r = run('dev'); check('dev restarts after an update and keeps the old file', 'set aside' in r.stdout and r.returncode == 0 and any('-old-' in x for x in os.listdir(home + '/results')), r.stdout + r.stderr); good = open(f).read(); open(f, 'w').write(good.replace('"lens_kl": ', '"lens_kl": 9')); r = run('confirm'); check('a broken instrument on dev blocks confirm', r.returncode and 'not allowed' in r.stderr, r.stderr); open(f, 'w').write(good)
        r = run('confirm'); check('confirm runs after dev', r.returncode == 0, r.stderr); r = run('confirm'); check('confirm will not run twice', 'counts once' in r.stdout, r.stdout)
        check('report command works', run('report').returncode == 0)
        open(pkg + '/questions.json', 'a').write(' '); r = run('confirm'); check('changed questions are refused', r.returncode and 'questions.json' in r.stderr, r.stderr)
print('ALL PASS' if not bad else f'{bad} FAILED'); sys.exit(bool(bad))
