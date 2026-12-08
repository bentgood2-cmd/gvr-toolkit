#!/usr/bin/env python3
"""Contract/differential fuzzer for more-itertools at HEAD -- find bugs with no
maintainer fix, grounded only in each function's documented contract or a
universally-agreed invariant. Any mismatch is a CANDIDATE to investigate by hand,
not a confirmed bug (no ground truth here)."""
import random, itertools as it
from itertools import islice, chain, groupby, permutations
import more_itertools as mi

def gen_lists(seed, allow_unhash=False):
    r = random.Random(seed)
    kind = r.randint(0, 6)
    n = r.randint(0, 6)
    if kind == 0: return []
    if kind == 1: return [r.randint(0, 3)]
    if kind == 2: return [r.randint(0, 2)] * n          # repeats
    if kind == 3: return [r.randint(0, 9) for _ in range(n)]
    if kind == 4: return list(range(n))                 # distinct
    if kind == 5: return [r.choice('ab') for _ in range(n)]
    return [r.randint(-3, 3) for _ in range(n)]

# (name, callable producing actual, callable producing expected) over a shared input xs
CHECKS = {
 'take':            (lambda xs, k: list(mi.take(k, iter(xs))),      lambda xs, k: list(islice(iter(xs), k))),
 'unique_everseen': (lambda xs: list(mi.unique_everseen(xs)),       lambda xs: list(dict.fromkeys(xs))),
 'unique_justseen': (lambda xs: list(mi.unique_justseen(xs)),       lambda xs: [k for k, _ in groupby(xs)]),
 'flatten':         (lambda xss: list(mi.flatten(xss)),             lambda xss: list(chain.from_iterable(xss))),
 'distinct_perms':  (lambda xs: sorted(mi.distinct_permutations(xs)), lambda xs: sorted(set(permutations(xs)))),
 'nth':             (lambda xs, k: mi.nth(iter(xs), k, None),       lambda xs, k: next(islice(iter(xs), k, None), None)),
 'pairwise':        (lambda xs: list(mi.pairwise(xs)),              lambda xs: list(zip(xs, xs[1:]))),
}
# invariant checks: (name, fn-of-xs returning (ok, note))
def inv_chunked(xs):
    for n in range(1, 5):
        chunks = list(mi.chunked(iter(xs), n))
        if list(chain.from_iterable(chunks)) != xs: return False, f"chunked n={n} loses items"
        if any(len(c) != n for c in chunks[:-1]): return False, f"chunked n={n} non-full interior"
        if chunks and len(chunks[-1]) > n: return False, f"chunked n={n} oversized last"
    return True, ""
def inv_partition(xs):
    f, t = mi.partition(lambda x: x % 2 == 0, iter(xs))
    f, t = list(f), list(t)
    if sorted(f + t) != sorted(xs): return False, "partition drops/dupes"
    if any(x % 2 == 0 for x in f) or any(x % 2 for x in t): return False, "partition misclassifies"
    return True, ""
def inv_split_at(xs):
    parts = list(mi.split_at(iter(xs), lambda x: x == 1))
    rebuilt = list(parts[0])
    for p in parts[1:]: rebuilt = rebuilt + [1] + list(p)
    # only valid if 1 is the separator; reconstruct must equal xs when 1s are separators
    return (rebuilt == xs), ("split_at reconstruction != original" if rebuilt != xs else "")
INVARIANTS = {'chunked': inv_chunked, 'partition': inv_partition, 'split_at': inv_split_at}

def run():
    cands = {}
    for seed in range(4000):
        xs = gen_lists(seed)
        for name, (act, exp) in CHECKS.items():
            try:
                if name in ('take', 'nth'):
                    k = seed % 5
                    a, e = act(xs, k), exp(xs, k)
                else:
                    a, e = act(xs), exp(xs)
                if a != e:
                    cands.setdefault(name, (xs, a, e))
            except Exception as ex:
                cands.setdefault(name, (xs, f'EXC {type(ex).__name__}: {ex}', 'no-exc'))
        for name, fn in INVARIANTS.items():
            try:
                ok, note = fn(xs)
                if not ok: cands.setdefault('inv:' + name, (xs, note, ''))
            except Exception as ex:
                cands.setdefault('inv:' + name, (xs, f'EXC {type(ex).__name__}: {ex}', ''))
    return cands

if __name__ == '__main__':
    print(f"more-itertools {mi.__version__} at HEAD; fuzzing contracts/invariants...\n")
    cands = run()
    if not cands:
        print("No contract/invariant violations found over 4000 seeds x "
              f"{len(CHECKS)+len(INVARIANTS)} checks. (Honest null result.)")
    else:
        for name, (xs, a, e) in cands.items():
            print(f"  CANDIDATE {name}: input={xs!r}\n     got={a!r}\n     exp={e!r}")
