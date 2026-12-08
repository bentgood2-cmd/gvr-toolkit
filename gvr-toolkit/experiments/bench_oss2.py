#!/usr/bin/env python3
"""Scaled reproduce phase with better detection.

v1 only recognized bugs whose fix ADDED a `def test_` (missed commits that modified
existing tests -> false skips). v2: overlay the fix's test file on the buggy parent,
find every test class the diff touches (added OR modified methods), run those classes,
and count the bug reproduced if any of their tests fail. Bigger, cleaner denominator
for an honest 'how many real bugs can we even set up with a ground-truth oracle'."""
import re, subprocess, sys, json, bench_oss as B

def touched_classes(sha, tst):
    diff = B.git('show', sha, '--', tst).stdout
    methods = set(re.findall(r'^[+-]\s*def (test_\w+)\(', diff, re.M))
    try: m2c = B.method_class_map(tst)   # requires overlaid test file on disk
    except Exception: return set()
    return {m2c[m] for m in methods if m in m2c}

def reproduce(sha):
    B.git('checkout', '-f', sha + '^'); B.git('clean', '-fd', 'tests', 'more_itertools')
    src, tst = B.changed_files(sha)
    msg = B.git('log', '-1', '--format=%s', sha).stdout.strip()[:52]
    if not src or not tst: return ('skip-shape', msg)
    B.git('checkout', sha, '--', tst)
    classes = touched_classes(sha, tst)
    if not classes: return ('skip-noclass', msg)
    failed_any = False; errored = False
    for cls in classes:
        try: code, out = B.pytest_node(f'{tst}::{cls}')
        except subprocess.TimeoutExpired: code = 9
        if code == 1: failed_any = True       # genuine test failure on buggy parent
        elif code not in (0,): errored = True  # collection/other
    if failed_any: return ('REPRODUCED', msg)
    return ('skip-nofail' + ('(err)' if errored else ''), msg)

def mine(n=60):
    out = []
    for c in B.git('log', '-i', '--grep=fix', '--format=%H', f'-n{n}').stdout.split():
        files = B.git('show', '--name-only', '--format=', c).stdout.split()
        s = [f for f in files if f.startswith('more_itertools/') and f.endswith('.py') and 'test' not in f]
        t = [f for f in files if 'test' in f and f.endswith('.py')]
        if len(s) == 1 and len(t) == 1: out.append(c)
    return out

if __name__ == '__main__':
    cands = mine(80)[:35]
    print(f"=== scaled reproduce over {len(cands)} single-file bugfix commits ===\n")
    results = []
    for c in cands:
        status, msg = reproduce(c)
        results.append((c[:9], status, msg))
    rep = [r for r in results if r[1] == 'REPRODUCED']
    for sha, status, msg in results:
        mark = 'OK ' if status == 'REPRODUCED' else '   '
        print(f"  {mark}{sha}  {status:16} {msg}")
    json.dump([r[0] for r in rep], open('/home/claude/reproduced_shas.json', 'w'))
    print(f"\n=== {len(rep)}/{len(cands)} reproduced (vs 4/11 with v1 detection) ===")
