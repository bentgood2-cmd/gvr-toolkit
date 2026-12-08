#!/usr/bin/env python3
"""Contract/differential fuzzer v2 -- type-correct inputs per check, plus deeper
probes on the combinatorial functions (set_partitions, partitions, powerset,
distinct_permutations) where open bugs are likelier. Grounded in documented
contracts / universal invariants. Candidates only; investigate by hand."""
import random
from itertools import islice, chain, groupby, permutations, combinations
import more_itertools as mi

def g_num(seed):
    r = random.Random(seed); n = r.randint(0, 7)
    return [r.randint(0, 3) for _ in range(n)]
def g_any(seed):
    r = random.Random(seed); n = r.randint(0, 7)
    return [r.choice([0, 1, 2, 'a', 'b']) for _ in range(n)]
def g_short(seed):
    r = random.Random(seed); n = r.randint(0, 5)
    return [r.choice('aab') for _ in range(n)]       # short, with repeats -> stresses distinct_*
def g_lol(seed):
    r = random.Random(seed); n = r.randint(0, 4)
    return [[r.randint(0, 5) for _ in range(r.randint(0, 3))] for _ in range(n)]

# differential checks: (gen, actual, expected)
CHECKS = {
 'take':            (g_any, lambda xs: list(mi.take(3, iter(xs))),        lambda xs: list(islice(iter(xs), 3))),
 'unique_everseen': (g_any, lambda xs: list(mi.unique_everseen(xs)),      lambda xs: list(dict.fromkeys(xs))),
 'unique_justseen': (g_any, lambda xs: list(mi.unique_justseen(xs)),      lambda xs: [k for k, _ in groupby(xs)]),
 'flatten':         (g_lol, lambda xs: list(mi.flatten(xs)),              lambda xs: list(chain.from_iterable(xs))),
 'pairwise':        (g_any, lambda xs: list(mi.pairwise(xs)),             lambda xs: list(zip(xs, xs[1:]))),
 'distinct_perms':  (g_short, lambda xs: sorted(mi.distinct_permutations(xs)), lambda xs: sorted(set(permutations(xs)))),
 'powerset':        (g_short, lambda xs: list(mi.powerset(xs)),
                     lambda xs: list(chain.from_iterable(combinations(xs, r) for r in range(len(xs) + 1)))),
}

def inv_chunked(xs):
    for n in range(1, 5):
        c = list(mi.chunked(iter(xs), n))
        if list(chain.from_iterable(c)) != xs: return False, f"n={n} loses items"
        if any(len(x) != n for x in c[:-1]): return False, f"n={n} non-full interior"
    return True, ""
def inv_partition(xs):
    f, t = mi.partition(lambda x: x % 2 == 0, iter(xs)); f, t = list(f), list(t)
    if sorted(f + t) != sorted(xs): return False, "drops/dupes"
    if any(x % 2 == 0 for x in f) or any(x % 2 for x in t): return False, "misclassifies"
    return True, ""
def inv_set_partitions(xs):
    if len(xs) > 6: xs = xs[:6]
    for k in range(1, len(xs) + 1):
        for part in mi.set_partitions(xs, k):
            if len(part) != k: return False, f"k={k}: wrong #parts"
            if any(len(p) == 0 for p in part): return False, f"k={k}: empty part"
            if sorted(chain.from_iterable(part)) != sorted(xs): return False, f"k={k}: not a partition of input"
    return True, ""
def inv_partitions(xs):
    for part in mi.partitions(xs):
        if list(chain.from_iterable(part)) != xs:          # order-preserving contiguous partition
            return False, "parts don't concatenate to input in order"
    return True, ""
def inv_windowed(xs):
    for n in range(1, 5):
        w = list(mi.windowed(xs, n))
        exp = max(0, len(xs) - n + 1) if len(xs) >= n else (1 if n > 0 else 0)
        if len(xs) >= n and len(w) != len(xs) - n + 1: return False, f"n={n}: wrong count {len(w)}"
    return True, ""
INVARIANTS = {'chunked': inv_chunked, 'partition': (inv_partition),
              'set_partitions': inv_set_partitions, 'partitions': inv_partitions, 'windowed': inv_windowed}
INV_GEN = {'partition': g_num, 'chunked': g_any, 'set_partitions': g_short,
           'partitions': g_any, 'windowed': g_any}

if __name__ == '__main__':
    print(f"more-itertools {mi.__version__} at HEAD; fuzz v2 (type-correct)...\n")
    cands = {}
    for seed in range(6000):
        for name, (gen, act, exp) in CHECKS.items():
            xs = gen(seed)
            try:
                a, e = act(xs), exp(xs)
                if a != e: cands.setdefault(name, (xs, a, e))
            except Exception as ex: cands.setdefault(name, (xs, f'EXC {type(ex).__name__}: {ex}', 'no-exc'))
        for name, fn in INVARIANTS.items():
            xs = INV_GEN[name](seed)
            try:
                ok, note = fn(xs)
                if not ok: cands.setdefault('inv:' + name, (xs, note, ''))
            except Exception as ex: cands.setdefault('inv:' + name, (xs, f'EXC {type(ex).__name__}: {ex}', ''))
    if not cands:
        print(f"No violations over 6000 seeds x {len(CHECKS)+len(INVARIANTS)} checks. (Honest null result.)")
    else:
        for name, (xs, a, e) in cands.items():
            print(f"  CANDIDATE {name}: input={xs!r}\n     got={a!r}\n     exp={e!r}\n")
