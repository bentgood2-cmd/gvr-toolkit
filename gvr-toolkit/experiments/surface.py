"""Surface the buggy function and failing test(s) for each newly-reproduced more-itertools
bug, so the generator can diagnose it blind."""

import bench_oss as B, ast, re
NEW = ['c6292147', 'e6ce1b0f', 'def2dabe', '6b1907de', 'd992be0d', '958990e2', 'f51a53bf']

def func_name(sha, src):
    for line in B.git('show', sha, '--', src).stdout.splitlines():
        m = re.match(r'@@.*@@\s*(?:async )?def (\w+)\(', line)
        if m: return m.group(1)
    for line in B.git('show', sha, '--', src).stdout.splitlines():
        m = re.match(r'@@.*@@\s*class (\w+)', line)
        if m: return 'class:' + m.group(1)
    return None

def read_func(src, name):
    txt = open(f'{B.REPO}/{src}').read(); key = f'def {name}(' if not name.startswith('class:') else f'class {name[6:]}'
    i = txt.find(key)
    if i < 0: return '(not found)'
    j = txt.find('\ndef ', i + 1); k = txt.find('\nclass ', i + 1)
    ends = [x for x in (j, k) if x > 0]; e = min(ends) if ends else i + 900
    return txt[i:min(e, i + 900)]

def touched_classes(sha, tst):
    diff = B.git('show', sha, '--', tst).stdout
    ms = set(re.findall(r'^[+-]\s*def (test_\w+)\(', diff, re.M))
    m2c = B.method_class_map(tst)
    return {m2c[m] for m in ms if m in m2c}

for sha in NEW:
    B.git('checkout', '-f', sha + '^'); B.git('clean', '-fd', 'tests', 'more_itertools')
    src, tst = B.changed_files(sha); B.git('checkout', sha, '--', tst)
    fn = func_name(sha, src)
    print("=" * 80); print(sha, '::', B.git('log', '-1', '--format=%s', sha).stdout.strip()[:60], '|| func =', fn)
    print("-- BUGGY --"); print(read_func(src, fn.replace('class:', 'class:')) if fn else '(no func)')
    for cls in sorted(touched_classes(sha, tst)):
        code, out = B.pytest_node(f'{tst}::{cls}')
        fails = [l for l in out.splitlines() if l.startswith('E ') or 'assert' in l.lower()][:4]
        tailsum = [l for l in out.splitlines() if 'passed' in l or 'failed' in l]
        print(f"-- TEST CLASS {cls}: {tailsum[-1].strip() if tailsum else '?'}")
        for l in fails: print("   ", l[:90])
    print()
