#!/usr/bin/env python3
"""Optimize exactly_n, proven by the oracle a correctness test can't be.

A pass/fail oracle is blind to a constant-factor optimization (rung 2's lesson:
the oracle defines what 'fixed' means). So: lock correctness with a differential
oracle, then A/B wall-clock the variants across input shapes. And don't assume the
'optimization' is a win -- the original's ilen() drains at C speed via a deque, so a
Python loop may lose. Measure.
"""
import time, random
from collections import deque, Counter
from itertools import islice, repeat
from operator import not_

def ilen(iterable):                       # the library's own fast C-level drain
    counter = iter(range(0))
    c = [0]
    d = deque(enumerate(iterable, 1), maxlen=1)
    return d[0][0] if d else 0

# ---------------- variants ----------------
def v_original(iterable, n, predicate=bool):      # parent formula (raises on n<=-2)
    return ilen(islice(filter(predicate, iterable), n + 1)) == n
def v_guard(iterable, n, predicate=bool):          # my correctness-only fix
    if n < 0: return False
    return ilen(islice(filter(predicate, iterable), n + 1)) == n
def v_mine(iterable, n, predicate=bool):           # my optimized: explicit short-circuit loop
    if n < 0: return False
    count = 0
    for _ in filter(predicate, iterable):
        count += 1
        if count > n: return False
    return count == n
def v_upstream(iterable, n, predicate=bool):       # Hettinger's committed version
    iterator = filter(predicate, iterable)
    if n <= 0:
        if n < 0: return False
        for _ in iterator: return False
        return True
    iterator = islice(iterator, n - 1, None)
    for _ in iterator:
        for _ in iterator: return False
        return True
    return False

_S = object()
def v_mine2(iterable, n, predicate=bool):          # iteration 2: offload the skip to islice (C)
    if n < 0: return False
    it = filter(predicate, iterable)
    if n == 0:
        return next(it, _S) is _S
    it = islice(it, n - 1, None)                   # skip first n-1 matches at C speed
    if next(it, _S) is _S: return False            # fewer than n matches
    return next(it, _S) is _S                       # exactly n iff nothing after the nth

FIXED = {'guard': v_guard, 'mine': v_mine, 'mine2': v_mine2, 'upstream': v_upstream}
ALL = {'original': v_original, **FIXED}

# ---------------- correctness oracle (differential vs brute) ----------------
def brute(xs, n, pred): return sum(1 for x in xs if pred(x)) == n
def correctness():
    preds = [bool, (lambda x: x > 5), not_]
    bad = {}
    for seed in range(400):
        r = random.Random(seed)
        xs = [r.randint(0, 9) for _ in range(r.randint(0, 12))]
        pred = preds[seed % 3]
        truthy = sum(1 for x in xs if pred(x))
        for n in range(-3, truthy + 3):
            exp = brute(xs, n, pred)
            for name, f in FIXED.items():                 # fixed variants: all n
                if f(xs, n, pred) != exp: bad.setdefault(name, (xs, n))
            if n >= 0 and v_original(xs, n, pred) != exp:   # original: only n>=0 (buggy on neg)
                bad.setdefault('original', (xs, n))
    # infinite-truthy sanity: all must say False without hanging (bounded by n+1)
    for name, f in ALL.items():
        if f(repeat(True), 100) is not False: bad.setdefault(name, 'repeat(True),100')
    return bad

# ---------------- timing A/B (correctness held fixed) ----------------
def bench(fn, build, reps=7):
    ts = []
    for _ in range(reps):
        a = build(); t0 = time.perf_counter(); fn(*a); ts.append(time.perf_counter() - t0)
    return sorted(ts)[len(ts) // 2]
SHAPES = {
    'count_many   (n=100k, all truthy)': lambda: ([1] * 200000, 100000, bool),
    'short_circuit(n=5, 200k truthy)  ': lambda: ([1] * 200000, 5, bool),
    'all_false    (n=0, drain 200k)   ': lambda: ([0] * 200000, 0, bool),
    'sparse       (n=5k, 10% truthy)  ': lambda: ([(i % 10 == 0) for i in range(200000)], 5000, bool),
}

if __name__ == '__main__':
    bad = correctness()
    print("=== correctness oracle (differential vs brute, incl. negative/0/empty/predicates) ===")
    print("  all four correct on the dimension it checks" if not bad else f"  FAILURES: {bad}")
    print("  (note: this oracle is BLIND to speed -- every variant below passes it)\n")
    print("=== timing A/B (median of 7; lower = faster) ===")
    names = list(ALL)
    print("  shape".ljust(38) + "".join(f"{n:>11}" for n in names))
    for label, build in SHAPES.items():
        row = {n: bench(ALL[n], build) for n in names}
        best = min(row.values())
        cells = "".join(f"{row[n]*1000:>9.2f}ms" + ("*" if row[n] == best else " ") for n in names)
        print(f"  {label}  {cells}")
    print("\n  * = fastest on that shape")
