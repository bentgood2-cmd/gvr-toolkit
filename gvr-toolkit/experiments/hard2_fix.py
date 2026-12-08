#!/usr/bin/env python3
"""Fixes for rung 2 (correct-output bugs), verified by the scaling / race oracles."""
from hard2 import evaluate

FIX = {
# Membership test against a list is O(n); over n items that's O(n^2). A set makes
# membership O(1) -> O(n) overall. Output (first-seen order) is unchanged.
'dedupe': '''
def dedupe(xs):
    seen=set(); out=[]
    for x in xs:
        if x not in seen:
            seen.add(x); out.append(x)
    return out
''',
# The double loop is O(n^2). One pass with a running multiset: for each x, every
# earlier value equal to target-x forms a pair. O(n), same count.
'pair_count': '''
from collections import Counter
def pair_count(a, target):
    seen=Counter(); c=0
    for x in a:
        c += seen[target-x]
        seen[x]+=1
    return c
''',
# The read-modify-write spanned get()/put() with no mutual exclusion, so concurrent
# threads interleaved and overwrote each other. A lock makes the whole RMW atomic.
'tally': '''
import threading
def tally(iters, nthreads):
    c=[0]; lock=threading.Lock()
    def get(): return c[0]
    def put(x): c[0]=x
    def work():
        for _ in range(iters):
            with lock:
                put(get()+1)
    ts=[threading.Thread(target=work) for _ in range(nthreads)]
    for t in ts: t.start()
    for t in ts: t.join()
    return c[0]
''',
}

if __name__ == '__main__':
    print("=== AFTER repair, same scaling / race oracles ===")
    n_ok = 0
    for name, ok, detail in evaluate(FIX):
        print(f"  {'PASS' if ok else 'FAIL'}  {name:10} {detail}")
        n_ok += ok
    print(f"\n{n_ok}/{len(FIX)} fixed and verified")
