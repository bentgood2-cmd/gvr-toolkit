"""Plants 14 bugs in gvr/limits.py, one at a time, and checks that each fails the test suite.
Run from gvr-toolkit/ after copying gvr/limits.py to /tmp/limits_v052.py; restores the original."""
import subprocess, shutil, sys
src = open('/tmp/limits_v052.py').read()
def once(old, new):
    assert src.count(old) == 1, old
    return src.replace(old, new)
cf = """    pt = dict(base)
    pt[lim.param] = _extreme(p, lim.target, confirm_eps)
    if constraint is not None and not constraint(pt):
        return False
"""
M = {
 'limit never taken (zero -> middle of range)': once("        return (p.typical[0] or 1.0) * eps", "        return sum(p.typical) / 2"),
 'tolerance 5x looser': once("            if d1 > tol and not", "            if d1 > 5 * tol and not"),
 'tolerance 10x looser': once("            if d1 > tol and not", "            if d1 > 10 * tol and not"),
 'infinite extreme uses typical range': once("        return (p.full or p.typical)[1] / eps", "        return p.typical[1] / eps"),
 'expected-zero branch always passes': once("            d = abs(a) / abs(b)", "            d = 0.0"),
 'seed ignored': once("        rng = random.Random(seed * 1000 + j)", "        rng = random.Random(j)"),
 'confirm: tolerance branch only': once("    return d2 <= tol or d2 <= shrink * d1", "    return d2 <= tol"),
 'confirm: shrink branch only': once("    return d2 <= tol or d2 <= shrink * d1", "    return d2 <= shrink * d1"),
 'confirm: constraint not checked': src.replace(cf, cf.replace("    if constraint is not None and not constraint(pt):\n        return False\n", "")),
 'confirm: overflow guard removed': once("    if not math.isfinite(d1):\n        return False\n", ""),
 'unchecked counted as passed': once("            rep.unchecked.append(lim.label)\n            continue", "            rep.passed.append(lim.label)\n            continue"),
 'constraint ignored at the extreme': once("            if constraint is not None and not constraint(pt):\n                continue\n            e = _call(exp_fn, pt)", "            e = _call(exp_fn, pt)"),
 'only first draw checked': once("            used += 1\n", "            used = draws\n"),
 'ok ignores failures': once("    rep.ok = not rep.failed", "    rep.ok = True"),
}
assert M['confirm: constraint not checked'] != src
missed = []
for name, text in M.items():
    open('gvr/limits.py', 'w').write(text)
    r = subprocess.run([sys.executable, '-m', 'pytest', 'tests/test_limits.py', 'tests/test_limits_properties.py',
                        '-q', '-x', '-p', 'no:cacheprovider'], capture_output=True, text=True, timeout=600,
                       env={'PYTHONPATH': '.', 'PATH': '/usr/bin:/bin:/usr/local/bin'})
    ok = r.returncode != 0
    if not ok: missed.append(name)
    print(f"{'CAUGHT' if ok else 'MISSED'}  {name}")
shutil.copy('/tmp/limits_v052.py', 'gvr/limits.py')
print('missed:', missed)
