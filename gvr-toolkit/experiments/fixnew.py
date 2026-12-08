"""Blind fixes for newly-reproduced more-itertools bugs (sliced, interleave_evenly,
one/only), each verified against its full test class."""

import bench_oss as B, re
SRC = 'more_itertools/more.py'

SHARED_OLD = (
"        for second in iterator:\n"
"            msg = (\n"
"                f'Expected exactly one item in iterable, but got {first!r}, '\n"
"                f'{second!r}, and perhaps more.'\n"
"            )\n"
"            raise too_long or ValueError(msg)\n")
SHARED_NEW = (
"        for second in iterator:\n"
"            if too_long is not None:\n"
"                raise too_long\n"
"            raise ValueError(\n"
"                f'Expected exactly one item in iterable, but got {first!r}, '\n"
"                f'{second!r}, and perhaps more.'\n"
"            )\n")

CASES = {
 '958990e2': ('sliced', [
   ("    iterator = takewhile(len, (seq[i : i + n] for i in count(0, n)))",
    "    if n < 0:\n        raise ValueError('n must not be negative')\n    iterator = takewhile(len, (seq[i : i + n] for i in count(0, n)))")]),
 'f51a53bf': ('interleave_evenly', [
   ("    delta_primary, deltas_secondary = lengths_desc[0], lengths_desc[1:]",
    "    if not lengths_desc:\n        return\n    delta_primary, deltas_secondary = lengths_desc[0], lengths_desc[1:]")]),
 'def2dabe': ('one/only', [
   (SHARED_OLD, SHARED_NEW),   # fixes BOTH one() and only() (identical block)
   ("    raise too_short or ValueError('too few items in iterable (expected 1)')",
    "    if too_short is not None:\n        raise too_short\n    raise ValueError('too few items in iterable (expected 1)')")]),
}

def touched_classes(sha, tst):
    diff = B.git('show', sha, '--', tst).stdout
    ms = set(re.findall(r'^[+-]\s*def (test_\w+)\(', diff, re.M))
    m2c = B.method_class_map(tst)
    return sorted({m2c[m] for m in ms if m in m2c})

print("=== blind fixes for NEW reproduced bugs, verified on FULL classes ===\n")
rate = 0
for sha, (name, edits) in CASES.items():
    B.git('checkout', '-f', sha + '^'); B.git('clean', '-fd', 'tests', 'more_itertools')
    src, tst = B.changed_files(sha); B.git('checkout', sha, '--', tst)
    p = f'{B.REPO}/{SRC}'; txt = open(p).read(); applied = True
    for old, new in edits:
        if old in txt: txt = txt.replace(old, new)
        else: applied = False
    open(p, 'w').write(txt)
    classes = touched_classes(sha, tst)
    allpass = applied; detail = []
    for cls in classes:
        code, out = B.pytest_node(f'{tst}::{cls}')
        t = [l for l in out.splitlines() if 'passed' in l or 'failed' in l]
        detail.append(f"{cls}: {t[-1].strip() if t else '?'}")
        if code != 0: allpass = False
    rate += allpass
    print(f"  {sha}  {name}  -> {'PASS' if allpass else 'FAIL'}\n     {'; '.join(detail)}")
print(f"\n=== {rate}/{len(CASES)} new bugs fixed blind (full-class verified) ===")
