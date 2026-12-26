"""Operating characteristics of mindtwin's frozen testbed analysis, measured on simulated models where the truth is known.

The simulator is world() from mindtwin/tests/test_testbed.py, copied unchanged except that it takes the question list and
seed explicitly. Every verdict comes from the frozen analysis itself (testbed.analyse, loaded from mindtwin/testbed, one of
the hash-locked files). Writes sim_results.json next to this file.

Usage: python3 simulate.py [SEEDS]      (default 1000 per condition)
"""
import importlib.machinery, importlib.util, json, os, random, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
MT = os.path.join(HERE, '..', '..', 'mindtwin')
l = importlib.machinery.SourceFileLoader('tb', os.path.join(MT, 'testbed'))
tb = importlib.util.module_from_spec(importlib.util.spec_from_loader('tb', l))
l.exec_module(tb)
Q = json.load(open(os.path.join(MT, 'questions.json')))
CONF = [q for q in Q if q['split'] == 'confirm']


def world(seed, items, present=0, used=0, similar=0, broken=False, alarms=.04, mirror=.9):
    """A simulated model (from tests/test_testbed.py). present: bridge is readable; used: answer depends on it;
    similar: erasing it hurts any use of the answer word. Effects are in units of the measurement noise."""
    g = random.Random(seed); rows = {}; ids = {w: [1] for q in items for w in (q['bridge'], q['answer'])}
    base = {q['id']: g.gauss(0, 3) for q in items}                       # words differ in how loud they are; that must not matter
    for q, dec in tb.plan(items, ids):
        n = lambda m=0: m + g.gauss(0, 1)
        rows[q['id']] = {'bridge_ids': [1], 'read': {q['id']: [n(base[q['id']] + present) for _ in range(8)], **{d['id']: [n(base[d['id']]) for _ in range(8)] for d in dec}},
            'two': {'right': g.random() < .85, 'said': 'x', 'said_after': 'y', 'p': .5, 'pieces': 1, 'lens_kl': 1 if broken else 1e-4, 'sham_kl': 1e-5, 'drop': n(used + similar), 'decoy_drops': [n() for _ in dec]},
            'one': {'right': True, 'drop': n(4), 'decoy_drop': n()}, 'copy': {'right': True, 'drop': n(similar)}, 'false_alarms': [g.random() < alarms for _ in range(2)],
            'mirror': [[k, k == 23 or k > 13 and g.random() < mirror] for k in range(1, 24, 2)], 'cold_right': False}
    return rows


def rates(pid, seeds, items, **k):
    c = {'SUPPORTED': 0, 'CONTRADICTED': 0, 'UNDECIDED': 0}; ns = []
    for s in range(seeds):
        p = {x['id']: x for x in tb.analyse(items, world(s, items, **k))[0]}[pid]
        c[p['verdict']] += 1; ns.append(p['n'])
    return {v: round(n / seeds, 4) for v, n in c.items()} | {'n_median': sorted(ns)[len(ns) // 2]}


def main():
    seeds = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    small = [q for g in ('capitals', 'currencies', 'authors') for q in [x for x in CONF if x['group'] == g][:9]]
    sets = {'full': CONF, 'half': small}
    t0, R = time.time(), {'seeds': seeds, 'questions': {k: len(v) for k, v in sets.items()}, 'sweeps': [], 'checks': []}
    for name, items in sets.items():
        for pid, knob in (('P1', 'present'), ('P2', 'used'), ('P3', 'used')):
            for d in (0, .25, .5, 1, 2, 4):
                R['sweeps'].append({'set': name, 'pred': pid, 'knob': knob, 'effect': d, **rates(pid, seeds, items, **{knob: d})})
        for a in (.02, .05, .10, .20, .30):
            R['sweeps'].append({'set': name, 'pred': 'P4', 'knob': 'alarms', 'effect': a, **rates('P4', seeds, items, alarms=a)})
        for m in (.3, .6, .9):
            R['sweeps'].append({'set': name, 'pred': 'P5', 'knob': 'mirror', 'effect': m, **rates('P5', seeds, items, mirror=m)})
        for pid in ('P2', 'P3'):
            R['checks'].append({'set': name, 'pred': pid, 'condition': 'similarity only (similar=4)', **rates(pid, seeds, items, similar=4)})
        R['checks'].append({'set': name, 'pred': 'I1', 'condition': 'broken lens', **rates('I1', seeds, items, broken=True)})
        R['checks'].append({'set': name, 'pred': 'I1', 'condition': 'working lens', **rates('I1', seeds, items)})
        print(name, 'done', round(time.time() - t0), 's', flush=True)
    R['seconds'] = round(time.time() - t0)
    json.dump(R, open(os.path.join(HERE, 'sim_results.json'), 'w'), indent=1)
    for r in R['sweeps'] + R['checks']:
        print(r)


if __name__ == '__main__':
    main()
