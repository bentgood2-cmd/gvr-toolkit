#!/usr/bin/env python3
"""Hardened per-domain probe distributions for triage/differential testing.

The recurring failure all session was weak input distributions (path graphs,
duplicate-heavy lists). This builds STRONG, deterministic probe sets per domain --
structural edges + distinct-valued + duplicate-heavy + negatives + sizes -- so
"equivalent on these probes" is a much stronger statement than before. Used by
triage to classify gate survivors (fix vs mutant differential)."""
import random, hard

def _qselect():
    out = []
    for a in [[0], [5], [1, 1], [2, 1], [1, 2], [0, 0, 0], [-1, -1], [3, 1, 2], [-5, 0, 5]]:
        out += [(a, k) for k in range(len(a))]
    for tag, lo, hi in [('distinct', None, None), ('dup', 0, 3), ('neg', -50, 50), ('wide', 0, 1000)]:
        for seed in range(250):
            r = random.Random(hash(tag) ^ seed); n = r.randint(1, 11)
            a = (lambda p: (r.shuffle(p), p)[1])(list(range(n))) if tag == 'distinct' \
                else [r.randint(lo, hi) for _ in range(n)]
            out.append((a, r.randint(0, n - 1)))
    return out

def _dijkstra():
    out = [(1, [], 0), (2, [], 0), (2, [(0, 1, 5)], 0), (3, [(0, 1, 1), (0, 2, 1)], 0),
           (3, [(0, 1, 2), (1, 2, 3), (0, 2, 10)], 0), (2, [(0, 1, 0)], 0),      # zero weight
           (2, [(0, 0, 1), (0, 1, 2)], 0), (3, [(0, 1, 1), (0, 1, 5)], 0)]       # self-loop, multi-edge
    for tag, p, wlo, whi in [('sparse', 0.3, 1, 9), ('dense', 0.8, 1, 9),
                              ('zeros', 0.5, 0, 2), ('wide', 0.5, 1, 500)]:
        for seed in range(150):
            r = random.Random(hash(tag) ^ seed); n = r.randint(2, 7); edges = []
            for u in range(n):
                for v in range(n):
                    if u != v and r.random() < p: edges.append((u, v, r.randint(wlo, whi)))
            out.append((n, edges, 0))
    return out

def _merge():
    out = [([],), ([(1, 1)],), ([(1, 2), (2, 3)],), ([(1, 5), (2, 3)],), ([(1, 10), (3, 4)],),
           ([(3, 4), (1, 2)],), ([(-5, -3), (-4, 0)],), ([(0, 0), (0, 0)],)]
    for tag in ['tight', 'wide', 'neg']:
        for seed in range(200):
            r = random.Random(hash(tag) ^ seed); k = r.randint(0, 6); iv = []
            base = (-20, 20) if tag == 'neg' else (0, 30 if tag == 'wide' else 8)
            for _ in range(k):
                a = r.randint(*base); b = a + r.randint(0, 5); iv.append((a, b))
            out.append((iv,))
    return out

PROBES = {'qselect': _qselect, 'dijkstra': _dijkstra, 'merge': _merge}

def classify(name, fix_src, mut_src):
    """Differential fix-vs-mutant over the hardened probe set."""
    inputs = PROBES[name]()
    f0 = hard.load(fix_src, name); f1 = hard.load(mut_src, name)
    for inp in inputs:
        try: a = hard.call(f0, *inp)
        except Exception as e: a = ('EXC', type(e).__name__)
        try: b = hard.call(f1, *inp)
        except Exception as e: b = ('EXC', type(e).__name__)
        if a != b:
            return 'TRUE-GAP', len(inputs), f"differs on {inp!r}: {a!r} vs {b!r}"
    return 'EQUIVALENT', len(inputs), None

if __name__ == '__main__':
    import agent, agent_gate as AG
    for name in ['qselect', 'dijkstra', 'merge']:
        fix = agent.F[name]
        survs = [(l, m) for l, m in AG.mutate_cmp(fix) if agent.verify(name, m)[0]]
        print(f"=== {name}: {len(survs)} survivor(s), hardened triage ({len(PROBES[name]())} probes) ===")
        for lbl, mut in survs:
            v, n, why = classify(name, fix, mut)
            print(f"  {lbl:16} {v:10} {'over '+str(n)+' probes' if v=='EQUIVALENT' else why}")
        if not survs: print("  (none)")
