"""Re-verify the blind fixes against their FULL test classes (not a single node) -- the
check that corrected the reported 5/5 to the true 3/5."""

import bench_oss as B
SRC = 'more_itertools/more.py'
# per bug: (my blind fix old->new, full test class(es) that must ALL pass)
CASES = {
 'fbd5513': ('chunked_even',
   ("    iterator = iter(iterable)\n\n    # Initialize a buffer to process the chunks while keeping",
    "    if n <= 0:\n        return\n    iterator = iter(iterable)\n\n    # Initialize a buffer to process the chunks while keeping"),
   ['ChunkedEvenTests']),
 '67fcf64': ('bucket',
   ("        self._validator = validator or (lambda x: True)",
    "        self._validator = (lambda x: True) if validator is None else validator"),
   ['BucketTests']),
 'edb3346': ('numeric_range.__reversed__',
   ("    def __reversed__(self):\n        return iter(",
    "    def __reversed__(self):\n        if self._len == 0:\n            return iter(())\n        return iter("),
   ['NumericRangeTests']),
 'be5793a': ('partial_product',
   ("    iterators = tuple(map(iter, iterables * repeat))",
    "    iterators = tuple(map(iter, tuple(map(tuple, iterables)) * repeat))"),
   ['PartialProductTests', 'GrayProductTests']),
}
print("=== RE-VERIFICATION against FULL test classes (not a single node) ===\n")
rate = 0
for sha, (name, (old, new), classes) in CASES.items():
    B.git('checkout', '-f', sha + '^'); B.git('clean', '-fd', 'tests', 'more_itertools')
    _, tst = B.changed_files(sha); B.git('checkout', sha, '--', tst)
    p = f'{B.REPO}/{SRC}'; txt = open(p).read()
    applied = old in txt
    if applied: open(p, 'w').write(txt.replace(old, new, 1))
    allpass = True; detail = []
    for cls in classes:
        code, out = B.pytest_node(f'{tst}::{cls}')
        if code == 5: continue                      # class absent in this repo state
        tail = [l for l in out.splitlines() if 'passed' in l or 'failed' in l]
        detail.append(f"{cls}: {tail[-1] if tail else '?'}")
        if code != 0: allpass = False
    ok = applied and allpass
    rate += ok
    print(f"  {sha}  {name}")
    print(f"    my blind fix -> {'PASS' if ok else 'FAIL'}   ({'; '.join(detail)})")
print(f"\n=== corrected blind fix rate on these 4: {rate}/4 (exactly_n = 5th, verified separately) ===")
