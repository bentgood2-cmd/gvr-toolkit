#!/usr/bin/env python3
"""#616 proposal: opt-in distinct= for set_partitions, verified.

set_partitions enumerates partitions POSITIONALLY, so a multiset like [1,1,2]
yields value-duplicate partitions (e.g. [[1],[1,2]] twice). This adds an opt-in
`distinct=True` that yields each partition once by value. Design choices made for
safety, not guesswork:
  - default distinct=False => identical to current behavior (no regression, nothing
    breaks; the maintainers can flip the default later if they want).
  - correctness is sound BY CONSTRUCTION: we only FILTER the existing complete
    enumeration, never add or alter a partition. The only things to verify are that
    the canonical key collapses exactly the value-equivalent partitions, and that
    distinct inputs are unchanged.
Oracle: the correct distinct set is the dedupe-by-value of the current output.
"""
import random
from collections import Counter
from itertools import permutations
import more_itertools as mi

def _canon(partition):
    # multiset-of-multisets canonical key: part -> multiset of its elements;
    # whole -> multiset of those parts. Equal partitions by value => equal key.
    parts = [frozenset(Counter(p).items()) for p in partition]
    return frozenset(Counter(parts).items())

def set_partitions(iterable, k=None, distinct=False):
    base = mi.set_partitions(iterable, k)
    if not distinct:
        return base
    def gen():
        seen = set()
        for part in base:
            key = _canon(part)
            if key not in seen:
                seen.add(key); yield part
    return gen()

def check():
    fails = []
    # 1) REGRESSION: default and distinct=True on DISTINCT elements == current output
    for seed in range(1500):
        r = random.Random(seed); n = r.randint(0, 6); xs = list(range(n))  # distinct
        k = r.choice([None] + list(range(1, n + 1))) if n else None
        cur = list(mi.set_partitions(xs, k))
        if list(set_partitions(xs, k)) != cur: fails.append(('default-regress', xs, k))
        if list(set_partitions(xs, k, distinct=True)) != cur: fails.append(('distinct-on-distinct', xs, k))
    # 2) MULTISET correctness: distinct=True yields each value-partition once, and the
    #    SET of partitions equals the set from the full enumeration (completeness).
    for seed in range(1500):
        r = random.Random(seed); n = r.randint(1, 6); xs = [r.randint(0, 2) for _ in range(n)]
        k = r.choice([None] + list(range(1, n + 1)))
        full = list(mi.set_partitions(xs, k))
        dist = list(set_partitions(xs, k, distinct=True))
        keys_full = {_canon(p) for p in full}
        keys_dist = [_canon(p) for p in dist]
        if len(keys_dist) != len(set(keys_dist)): fails.append(('has-dups', xs, k))
        if set(keys_dist) != keys_full: fails.append(('incomplete', xs, k))
        # each yielded partition really partitions the input multiset
        for p in dist:
            if Counter(x for part in p for x in part) != Counter(xs): fails.append(('not-a-partition', xs, k, p))
    return fails

if __name__ == '__main__':
    print(f"more-itertools {mi.__version__}; verifying #616 opt-in distinct=\n")
    fails = check()
    if fails:
        print(f"  {len(fails)} FAILURES: {fails[:5]}")
    else:
        print("  PASS: default unchanged (3000 distinct-input checks identical to current);")
        print("        distinct=True deduplicates correctly & completely (3000 multiset checks).")
    # concrete demo of the reported case
    print("\n  #616 example [1,1,2], k=None:")
    print("    current  (", len(list(mi.set_partitions([1,1,2]))), "partitions, with a value-duplicate):")
    for p in mi.set_partitions([1,1,2]): print("       ", p)
    print("    distinct (", len(list(set_partitions([1,1,2], distinct=True))), "partitions):")
    for p in set_partitions([1,1,2], distinct=True): print("       ", p)
