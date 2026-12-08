"""Apply the first batch of blind fixes to the reproduced more-itertools bugs and
verify each against its regression test, then print upstream's actual fix for comparison."""

import bench_oss as B, json
state = {r['sha']: r for r in json.load(open('bench_state.json')) if r['status'] == 'REPRODUCED'}
SRC = 'more_itertools/more.py'
FIXES = {
 'fbd5513': (  # chunked_even: guard non-positive n BEFORE consuming the source
   "    iterator = iter(iterable)\n\n    # Initialize a buffer to process the chunks while keeping",
   "    if n <= 0:\n        return\n    iterator = iter(iterable)\n\n    # Initialize a buffer to process the chunks while keeping"),
 '67fcf64': (  # bucket: a falsey validator must not be replaced by the default
   "        self._validator = validator or (lambda x: True)",
   "        self._validator = (lambda x: True) if validator is None else validator"),
 'edb3346': (  # numeric_range.__reversed__: empty range -> empty iterator
   "    def __reversed__(self):\n        return iter(",
   "    def __reversed__(self):\n        if self._len == 0:\n            return iter(())\n        return iter("),
 'be5793a': (  # partial_product: materialize iterables to tuples before repeating
   "    iterators = tuple(map(iter, iterables * repeat))",
   "    iterators = tuple(map(iter, tuple(map(tuple, iterables)) * repeat))"),
}
results = {}
for sha, (old, new) in FIXES.items():
    B.git('checkout', '-f', sha + '^'); B.git('clean', '-fd', 'tests', 'more_itertools')
    _, tst = B.changed_files(sha); B.git('checkout', sha, '--', tst)
    p = f'{B.REPO}/{SRC}'; txt = open(p).read()
    if old not in txt:
        results[sha] = ('APPLY-FAIL', None, ''); continue
    open(p, 'w').write(txt.replace(old, new, 1))
    node = state[sha]['nodes'][0]
    code, out = B.pytest_node(node)
    up = B.git('show', sha, '--', SRC).stdout.splitlines()
    ups = [l for l in up if l[:1] in '+-' and not l.startswith('+++') and not l.startswith('---')]
    results[sha] = ('PASS' if code == 0 else 'FAIL', node.split('::', 1)[1], '\n'.join('      ' + l for l in ups[:12]))
print("=== BLIND FIX RESULTS (me as generator, real upstream regression tests) ===\n")
for sha, r in results.items():
    print(f"  {sha}  {state[sha]['msg']}")
    print(f"    my fix -> {r[0]}   [{r[1]}]")
    print("    upstream's actual source change:"); print(r[2]); print()
n_pass = sum(1 for r in results.values() if r[0] == 'PASS')
print(f"=== {n_pass}/{len(FIXES)} blind fixes pass the real regression tests ===")
