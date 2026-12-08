#!/usr/bin/env python3
"""Deeper hunt: index/inverse/combinatorial functions vs itertools enumeration and
round-trip inverses. Strong oracles, bug-prone functions. Candidates only."""
import random
from itertools import combinations, permutations, product
import more_itertools as mi

def small(seed, lo=1, hi=5):
    r = random.Random(seed); n = r.randint(lo, hi)
    return [r.randint(0, 4) for _ in range(n)]       # repeats on purpose

def run():
    c = {}
    for seed in range(8000):
        r = random.Random(seed ^ 0x9e3779b9)
        xs = small(seed)
        n = len(xs)
        rr = r.randint(0, n)
        # nth_combination vs enumeration
        combs = list(combinations(xs, rr))
        if combs:
            i = r.randrange(len(combs))
            try:
                got = mi.nth_combination(xs, rr, i)
                if got != combs[i]: c.setdefault('nth_combination', (xs, rr, i, got, combs[i]))
            except Exception as e: c.setdefault('nth_combination!', (xs, rr, i, repr(e), combs[i]))
        # nth_permutation vs enumeration
        perms = list(permutations(xs, rr))
        if perms:
            i = r.randrange(len(perms))
            try:
                got = mi.nth_permutation(xs, rr, i)
                if got != perms[i]: c.setdefault('nth_permutation', (xs, rr, i, got, perms[i]))
            except Exception as e: c.setdefault('nth_permutation!', (xs, rr, i, repr(e), perms[i]))
        # combination_index inverse: index of a real combination round-trips
        if combs:
            i = r.randrange(len(combs)); elt = combs[i]
            try:
                idx = mi.combination_index(elt, xs)
                back = mi.nth_combination(xs, len(elt), idx)
                if back != elt: c.setdefault('combination_index-roundtrip', (xs, elt, idx, back))
            except Exception as e: c.setdefault('combination_index!', (xs, elt, repr(e), ''))
        # run_length round-trip
        try:
            rt = list(mi.run_length.decode(mi.run_length.encode(xs)))
            if rt != xs: c.setdefault('run_length-roundtrip', (xs, rt, ''))
        except Exception as e: c.setdefault('run_length!', (xs, repr(e), ''))
        # distinct_combinations vs sorted(set(combinations))
        try:
            dc = sorted(mi.distinct_combinations(xs, rr))
            ex = sorted(set(combinations(xs, rr)))
            if dc != ex: c.setdefault('distinct_combinations', (xs, rr, dc, ex))
        except Exception as e: c.setdefault('distinct_combinations!', (xs, rr, repr(e), ''))
    return c

if __name__ == '__main__':
    print(f"more-itertools {mi.__version__}; deep hunt on combinatorial/index fns...\n")
    c = run()
    if not c: print("No violations over 8000 seeds. (Honest null result.)")
    for name, tup in c.items():
        print(f"  CANDIDATE {name}: {tup!r}")
