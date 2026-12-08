#!/usr/bin/env python3
"""Rung 2: bugs where the OUTPUT is correct, so the oracle is the hard part.

 - 'scale' bugs: accidentally quadratic. Oracle times the function across growing
   inputs, fits a log-log slope, and fails if growth is super-linear. It also
   checks output correctness, so "fast but wrong" fails too.
 - 'race' bug: a non-atomic read-modify-write. Oracle stress-schedules many
   threads over several trials and checks the conservation invariant; a single
   lucky run isn't enough to pass.

This is where the method degrades gracefully: the generator can propose a fix,
but trust now rests on an oracle that is noisy (timing) or nondeterministic
(scheduling) rather than a clean reference.
"""
import time, math, random, threading
from collections import deque

BUGGY = {
'dedupe': '''
def dedupe(xs):
    seen=[]; out=[]
    for x in xs:
        if x not in seen:          # membership on a list -> O(n) each -> O(n^2)
            seen.append(x); out.append(x)
    return out
''',
'pair_count': '''
def pair_count(a, target):
    n=len(a); c=0
    for i in range(n):
        for j in range(i+1,n):     # O(n^2) double loop; a hashmap does it in O(n)
            if a[i]+a[j]==target: c+=1
    return c
''',
'tally': '''
import threading
def tally(iters, nthreads):
    c=[0]
    def get(): return c[0]
    def put(x): c[0]=x
    def work():
        for _ in range(iters):
            put(get()+1)           # read-modify-write across calls: not atomic, loses updates
    ts=[threading.Thread(target=work) for _ in range(nthreads)]
    for t in ts: t.start()
    for t in ts: t.join()
    return c[0]
''',
}

# ---------- references & input builders ----------
def ref_dedupe(xs): return list(dict.fromkeys(xs))
def build_dedupe(n): return (random.Random(0).sample(range(n * 3), n),)   # all-unique, worst case
def ref_pair_count(a, target):
    from collections import Counter
    seen = Counter(); c = 0
    for x in a:
        c += seen[target - x]; seen[x] += 1
    return c
def build_pair_count(n):
    r = random.Random(0); return ([r.randint(0, 20) for _ in range(n)], 20)

# ---------- oracles ----------
def median_time(fn, build, n, R=3):
    ts = []
    for _ in range(R):
        inp = build(n); t0 = time.perf_counter(); fn(*inp); ts.append(time.perf_counter() - t0)
    return sorted(ts)[len(ts) // 2]
def oracle_scale(fn, build, ref, sizes=(500, 1000, 2000, 4000), slope_max=1.5):
    inp = build(sizes[0])
    if fn(*inp) != ref(*inp): return False, "WRONG OUTPUT (correctness gate)"
    times = [median_time(fn, build, n) for n in sizes]
    slope = math.log(times[-1] / times[0]) / math.log(sizes[-1] / sizes[0])
    ok = slope < slope_max
    return ok, f"log-log slope={slope:.2f} -> {'linear-ish' if ok else 'SUPER-LINEAR'}; t={[round(x,4) for x in times]}"
def oracle_race(fn, iters=50000, nthreads=8, trials=3):
    import sys
    exp = iters * nthreads
    old = sys.getswitchinterval(); sys.setswitchinterval(1e-6)            # force frequent context switches
    try: got = [fn(iters, nthreads) for _ in range(trials)]
    finally: sys.setswitchinterval(old)
    ok = all(g == exp for g in got)
    lost = [exp - g for g in got]
    return ok, f"expected {exp} each; lost updates per trial={lost}"

ORACLE = {
    'dedupe':     lambda fn: oracle_scale(fn, build_dedupe, ref_dedupe),
    'pair_count': lambda fn: oracle_scale(fn, build_pair_count, ref_pair_count),
    'tally':      lambda fn: oracle_race(fn),
}

def load(src, name): ns = {}; exec(src, ns); return ns[name]
def evaluate(sources):
    rows = []
    for name in BUGGY:
        src = sources.get(name, BUGGY[name])
        try: ok, detail = ORACLE[name](load(src, name))
        except Exception as e: ok, detail = False, f"error: {type(e).__name__}: {e}"
        rows.append((name, ok, detail))
    return rows

if __name__ == '__main__':
    print("=== BUGGY baseline (output is correct; oracle probes scaling / scheduling) ===")
    for name, ok, detail in evaluate({}):
        print(f"  {'PASS' if ok else 'FAIL'}  {name:8} {detail}")
