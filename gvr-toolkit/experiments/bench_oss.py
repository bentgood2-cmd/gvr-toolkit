#!/usr/bin/env python3
"""Real-bug benchmark harness (BugsInPy-style) for more-itertools.

For each bugfix commit C:
  1. check out the buggy parent C^
  2. overlay ONLY the test file from C (the regression test = the oracle)
  3. find the test methods C added, and confirm they FAIL on the buggy code
  4. surface the buggy function + the failing assertion -- the generator's input
     (blind to C's source fix)
Later, apply a candidate fix and re-run the same test node to verify.

Keeps HEAD pristine per commit with `git checkout -f`. Records skips honestly.
"""
import ast, json, subprocess, sys, re

REPO = '/home/claude/oss/repo'
def git(*a, timeout=60):
    return subprocess.run(['git', '-C', REPO, *a], capture_output=True, text=True, timeout=timeout)
def pytest_node(node, timeout=60):
    p = subprocess.run([sys.executable, '-m', 'pytest', node, '-q', '--no-header', '-p', 'no:cacheprovider'],
                       cwd=REPO, capture_output=True, text=True, timeout=timeout)
    return p.returncode, p.stdout + p.stderr

def changed_files(sha):
    out = git('show', '--name-only', '--format=', sha).stdout.split()
    src = [f for f in out if f.startswith('more_itertools/') and f.endswith('.py') and 'test' not in f]
    tst = [f for f in out if 'test' in f and f.endswith('.py')]
    return (src[0] if src else None), (tst[0] if tst else None)

def added_tests(sha, tst):
    diff = git('show', sha, '--', tst).stdout
    names = []
    for line in diff.splitlines():
        m = re.match(r'\+\s*def (test_\w+)\(', line)
        if m: names.append(m.group(1))
    return names

def func_name_from_srchunk(sha, src):
    # the hunk header names the enclosing def -- that's the name, not the fix body
    for line in git('show', sha, '--', src).stdout.splitlines():
        m = re.match(r'@@.*@@\s*def (\w+)\(', line)
        if m: return m.group(1)
    return None

def method_class_map(path):
    tree = ast.parse(open(f'{REPO}/{path}').read())
    out = {}
    for cls in [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]:
        for fn in [n for n in cls.body if isinstance(n, ast.FunctionDef)]:
            out[fn.name] = cls.name
    return out

def read_func(src, name):
    txt = open(f'{REPO}/{src}').read()
    i = txt.find(f'def {name}(')
    if i < 0: return '(not found)'
    j = txt.find('\ndef ', i + 1)
    body = txt[i:j if j > 0 else i + 1200]
    return body if len(body) < 1400 else body[:1400] + '\n    ...'

def setup_and_reproduce(sha):
    r = {'sha': sha[:9]}
    git('checkout', '-f', sha + '^'); git('clean', '-fd', 'tests', 'more_itertools')
    src, tst = changed_files(sha)
    r['msg'] = git('log', '-1', '--format=%s', sha).stdout.strip()[:55]
    if not src or not tst:
        r['status'] = 'skip: not 1 src + 1 test'; return r
    names = added_tests(sha, tst)
    git('checkout', sha, '--', tst)                       # overlay the oracle tests
    if not names:
        r['status'] = 'skip: no added test methods'; return r
    try: m2c = method_class_map(tst)
    except Exception as e:
        r['status'] = f'skip: test parse {e}'; return r
    failing = []
    for nm in names:
        cls = m2c.get(nm)
        if not cls: continue
        node = f'{tst}::{cls}::{nm}'
        try: code, _ = pytest_node(node)
        except subprocess.TimeoutExpired: code = 'TIMEOUT'
        if code != 0: failing.append(node)                # fails on buggy parent = reproduced
    if not failing:
        r['status'] = 'skip: added tests pass on parent (not a repro)'; return r
    fname = func_name_from_srchunk(sha, src)
    r.update(status='REPRODUCED', src=src, tst=tst, func=fname, nodes=failing,
             buggy=read_func(src, fname) if fname else '(n/a)')
    return r

CANDIDATES = ['fbd5513', '67fcf64', '958990e', 'f51a53b', 'edb3346',
              '06f3181', 'def2d82', 'd71c4ad', 'be5793a', '073d234', 'b0aa91e']

if __name__ == '__main__':
    results = []
    for sha in CANDIDATES:
        try: results.append(setup_and_reproduce(sha))
        except Exception as e: results.append({'sha': sha[:9], 'status': f'error: {e}'})
    json.dump(results, open('/home/claude/bench_state.json', 'w'), indent=1)
    rep = [r for r in results if r['status'] == 'REPRODUCED']
    print(f"=== REPRODUCE PHASE: {len(rep)}/{len(CANDIDATES)} set up cleanly ===\n")
    for r in results:
        print(f"  {r['sha']:10} {r['status']:40} {r.get('msg','')}")
    print(f"\nState saved for {len(rep)} reproduced bugs -> bench_state.json")