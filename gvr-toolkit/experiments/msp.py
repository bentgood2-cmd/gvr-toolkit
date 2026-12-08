#!/usr/bin/env python3
"""Direct multiset set-partition generator: yields only the distinct partitions,
no Bell(n) generate-and-filter. Verified against the current distinct=True output.

Idea: group the multiset into distinct values with counts -> a count vector.
A partition is a multiset of block-vectors (each 0<=b[i]<=count[i], nonzero)
summing to the count vector. To emit each multiset-of-blocks exactly once, require
the blocks in non-increasing lexicographic order (a unique canonical form).
"""
from collections import Counter
from itertools import product
import more_itertools as mi

def msp(iterable, k=None, min_size=None, max_size=None):
    L = list(iterable); n = len(L)
    if n == 0:
        return                      # match existing: empty iterable yields no partitions
    if k is not None:
        if k < 1:
            raise ValueError("Can't partition in a negative or zero number of groups")
        if k > n:
            return
    mn = 0 if min_size is None else min_size
    mx = n if max_size is None else max_size
    if mn > mx:
        return
    counts = Counter(L); vals = list(counts); cnts = tuple(counts[v] for v in vals); m = len(vals)

    def vec_parts(rem, prev):
        if not any(rem):
            yield []
            return
        for b in product(*[range(r, -1, -1) for r in rem]):   # descending lex
            if not any(b):
                continue
            if prev is not None and b > prev:                 # enforce non-increasing blocks
                continue
            newrem = tuple(rem[i] - b[i] for i in range(m))
            for tail in vec_parts(newrem, b):
                yield [b, *tail]

    for part in vec_parts(cnts, None):
        if k is not None and len(part) != k:
            continue
        if any(not (mn <= sum(b) <= mx) for b in part):
            continue
        yield [[vals[i] for i in range(m) for _ in range(b[i])] for b in part]

# ---- verify against current distinct=True (ground truth set) ----
def canon(part):
    return frozenset(Counter(frozenset(Counter(p).items()) for p in part).items())

def verify():
    import random
    fails = 0; checks = 0
    datas = [[], [1], [1,1], [1,2], [1,1,2], [0,0,0], [1,1,2,2], [0,0,1,2],
             [1,1,1,2,2], [0,0,0,0,1], [1,2,3], [1,1,2,3,3]]
    for data in datas:
        n = len(data)
        ks = [None] + list(range(1, n + 1))
        sizes = [(None, None), (2, None), (None, 2), (1, 2)]
        for k in ks:
            for mn, mx in sizes:
                checks += 1
                try:
                    ref = list(mi.set_partitions(data, k, mn, mx, distinct=True))
                except ValueError:
                    continue
                new = list(msp(data, k, mn, mx))
                rk = Counter(canon(p) for p in ref); nk = Counter(canon(p) for p in new)
                if rk != nk or len(new) != len(set(canon(p) for p in new)):
                    fails += 1
                    if fails <= 4:
                        print(f"  MISMATCH data={data} k={k} size=({mn},{mx}): ref={len(ref)} new={len(new)}")
                # each is a valid partition of the multiset
                for p in new:
                    if Counter(x for blk in p for x in blk) != Counter(data):
                        fails += 1; print(f"  NOT-A-PARTITION data={data}: {p}")
    print(f"  {checks-fails}/{checks} configs match current distinct=True exactly" if not fails
          else f"  {fails} FAILURES of {checks}")
    return fails

def bench():
    import time
    print("  speed (direct generator vs current generate-and-filter):")
    for n in [8, 9, 10, 11, 12]:
        xs = [0] * n
        t0 = time.perf_counter(); a = sum(1 for _ in mi.set_partitions(xs, distinct=True)); t1 = time.perf_counter()
        t2 = time.perf_counter(); b = sum(1 for _ in msp(xs)); t3 = time.perf_counter()
        assert a == b, (a, b)
        print(f"    [0]*{n:<3} ({a} distinct)  current={ (t1-t0)*1000:9.2f}ms  direct={(t3-t2)*1000:7.2f}ms  speedup={(t1-t0)/(t3-t2):6.0f}x")

if __name__ == '__main__':
    print(f"more-itertools {mi.__version__}; verifying + benchmarking direct multiset generator\n")
    f = verify()
    if not f: bench()
