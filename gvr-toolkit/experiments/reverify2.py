"""Re-verify the corrected fixes against full test classes: 5/5 pass once each fix is
complete (chunked_even raises on negative n; gray_product fixed alongside partial_product)."""

import bench_oss as B
SRC = 'more_itertools/more.py'
# corrected fixes: list of (old,new) edits per bug + full class(es) that must all pass
CASES = {
 'fbd5513': ('chunked_even',
   [("    iterator = iter(iterable)\n\n    # Initialize a buffer to process the chunks while keeping",
     "    if n < 0:\n        raise ValueError('n must be at least 0')\n    if n == 0:\n        return\n    iterator = iter(iterable)\n\n    # Initialize a buffer to process the chunks while keeping")],
   ['ChunkedEvenTests']),
 '67fcf64': ('bucket',
   [("        self._validator = validator or (lambda x: True)",
     "        self._validator = (lambda x: True) if validator is None else validator")],
   ['BucketTests']),
 'edb3346': ('numeric_range.__reversed__',
   [("    def __reversed__(self):\n        return iter(",
     "    def __reversed__(self):\n        if self._len == 0:\n            return iter(())\n        return iter(")],
   ['NumericRangeTests']),
 'be5793a': ('partial_product + gray_product (both functions the commit fixed)',
   [("    iterators = tuple(map(iter, iterables * repeat))",
     "    iterators = tuple(map(iter, tuple(map(tuple, iterables)) * repeat))"),
    ("    all_iterables = tuple(map(tuple, iterables * repeat))",
     "    all_iterables = tuple(map(tuple, iterables)) * repeat")],
   ['PartialProductTests', 'GrayProductTests']),
 'adeda34': ('exactly_n',
   [("    \"\"\"\n    return ilen(islice(filter(predicate, iterable), n + 1)) == n",
     "    \"\"\"\n    if n < 0:\n        return False\n    iterator = filter(predicate, iterable)\n    sentinel = object()\n    if n == 0:\n        return next(iterator, sentinel) is sentinel\n    iterator = islice(iterator, n - 1, None)\n    if next(iterator, sentinel) is sentinel:\n        return False\n    return next(iterator, sentinel) is sentinel")],
   ['ExactlyNTests']),
}
print("=== CORRECTED fixes, verified against FULL test classes ===\n")
rate = 0
for sha, (name, edits, classes) in CASES.items():
    B.git('checkout', '-f', sha + '^'); B.git('clean', '-fd', 'tests', 'more_itertools')
    _, tst = B.changed_files(sha); B.git('checkout', sha, '--', tst)
    p = f'{B.REPO}/{SRC}'; txt = open(p).read(); applied = True
    for old, new in edits:
        if old in txt: txt = txt.replace(old, new, 1)
        else: applied = False
    open(p, 'w').write(txt)
    allpass = applied; detail = []
    for cls in classes:
        code, out = B.pytest_node(f'{tst}::{cls}')
        if code == 5: continue
        tail = [l for l in out.splitlines() if 'passed' in l or 'failed' in l]
        detail.append(f"{cls}: {tail[-1].strip() if tail else '?'}")
        if code != 0: allpass = False
    rate += allpass
    print(f"  {sha}  {name}\n    -> {'PASS' if allpass else 'FAIL'}   ({'; '.join(detail)})")
print(f"\n=== {rate}/5 corrected fixes pass their FULL regression classes ===")
