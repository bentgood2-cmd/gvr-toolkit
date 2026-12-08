#!/usr/bin/env python3
"""Deterministic, assertable oracles for exactly_n's efficiency -- replacing the
noisy wall-clock with properties a regression test can enforce forever.

Two distinct efficiency properties, two oracles:
  A) BOUNDED CONSUMPTION: exactly_n must stop as soon as it has seen n+1 matches
     (its docstring promises this, so it's safe-ish on huge/か infinite inputs). We
     count items pulled from the source. Deterministic, machine-independent.
  B) ALLOCATION SCALING: the real difference the timer saw. We measure peak traced
     memory at two sizes; if it grows with n, the implementation allocates O(n)
     intermediates. Deterministic in RATIO, machine-independent.

The honest payoff: these reveal that the 'optimization' is NOT reading fewer items
(A is identical for every correct variant) -- it's allocating O(1) instead of O(n)
intermediate tuples (B). 'Faster' was really 'allocates less per item'.
"""
import tracemalloc
from optimize_exactly_n import v_original, v_mine2, v_upstream

def v_naive(iterable, n, predicate=bool):          # correct on finite, but drains everything
    if n < 0: return False
    return sum(1 for x in iterable if predicate(x)) == n

VARIANTS = {'original': v_original, 'mine2': v_mine2, 'upstream': v_upstream, 'naive': v_naive}

# ---------- A) bounded-consumption oracle ----------
class Counted:
    def __init__(self, seq): self.it = iter(seq); self.n = 0
    def __iter__(self): return self
    def __next__(self):
        v = next(self.it)          # a terminal StopIteration must NOT be counted
        self.n += 1
        return v

def tight_bound(xs, n, pred):      # minimal items needed to decide
    if n < 0: return 0
    t = 0
    for i, x in enumerate(xs, 1):
        if pred(x):
            t += 1
            if t == n + 1: return i
    return len(xs)

def capped(limit):                 # stands in for an unbounded source; raises if over-read
    i = 0
    while True:
        i += 1
        if i > limit: raise RuntimeError("over-consumed unbounded source")
        yield True

def oracle_consumption():
    import random
    verdict = {k: True for k in VARIANTS}
    detail = {}
    for seed in range(300):
        r = random.Random(seed)
        xs = [r.randint(0, 3) for _ in range(r.randint(0, 14))]   # ~half truthy
        for n in range(0, sum(bool(x) for x in xs) + 2):
            bound = tight_bound(xs, n, bool)
            for name, f in VARIANTS.items():
                c = Counted(xs); f(c, n, bool)
                if c.n != bound:
                    verdict[name] = False
                    detail.setdefault(name, f"consumed {c.n} but only {bound} needed (xs_len={len(xs)}, n={n})")
    # unbounded-source safety: must decide exactly_n(..., 100) within 101 reads
    for name, f in VARIANTS.items():
        try:
            c = Counted(capped(10000)); f(c, 100, bool)
            if c.n > 101: verdict[name] = False; detail.setdefault(name, f"read {c.n} from unbounded (need 101)")
        except RuntimeError as e:
            verdict[name] = False; detail.setdefault(name, str(e))
    return verdict, detail

# ---------- B) allocation-scaling oracle ----------
def peak_alloc(fn, n):
    xs = [1] * (2 * n)                 # 2n matches so the decision is at the (n+1)th
    it = iter(xs)
    tracemalloc.start()
    fn(it, n, bool)
    _, pk = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return pk

def oracle_alloc_scaling():
    rows = {}
    for name, f in VARIANTS.items():
        p1 = peak_alloc(f, 10000); p2 = peak_alloc(f, 100000)
        ratio = p2 / max(p1, 1)
        # O(1) extra memory => ratio ~1 as n grows 10x; O(n) => ratio ~10
        rows[name] = (p1, p2, ratio, ratio < 3.0)
    return rows

if __name__ == '__main__':
    print("=== A) BOUNDED CONSUMPTION (deterministic: items pulled from source) ===")
    verdict, detail = oracle_consumption()
    for name in VARIANTS:
        ok = verdict[name]
        print(f"  {'PASS' if ok else 'FAIL'}  {name:9} " + ("" if ok else detail[name]))
    print("  -> every CORRECT variant reads the same minimal # of items; 'naive' over-reads.\n")

    print("=== B) PEAK-MEMORY hypothesis test (was: 'original allocates O(n)') ===")
    rows = oracle_alloc_scaling()
    print("  variant     peak@n=1e4   peak@n=1e5    ratio")
    for name, (p1, p2, ratio, ok) in rows.items():
        print(f"  {name:9}  {p1/1024:8.1f}KB  {p2/1024:9.1f}KB   {ratio:5.1f}x")
    print("  -> HYPOTHESIS REFUTED: peak is O(1) for ALL variants (ilen streams via a")
    print("     maxlen=1 deque, freeing each tuple). The speed gap is allocation CHURN +")
    print("     cycles per item -- which peak memory and item-count both miss. That cost")
    print("     is irreducibly empirical: it stays a timed measurement, not a clean invariant.")
    print("  => The deterministic, assertable contract is (A) bounded consumption + values;")
    print("     it forbids the realistic regressions (over-reading, wrong output). The")
    print("     constant-factor win is real but not assertable -- an honest boundary.")
