#!/usr/bin/env python3
"""Coverage gate via mutation testing -- closes the gap the benchmark exposed.

A fix can pass every test and still be wrong where the tests are silent (the
chunked_even case: `if n <= 0: return` passed, but the suite never checked
negative n, so it diverged from upstream unnoticed). Mutation testing surfaces
exactly that: mutate the fixed function; any mutant that STILL passes the whole
suite is a behavior the tests don't pin down. Survivors in the changed region =>
the gate ESCALATES (don't auto-merge) and names the missing test.
"""
import ast, re, bench_oss as B

SRC = 'more_itertools/more.py'
_OPS = ['<=', '>=', '==', '!=', '<', '>']
_OPPAT = re.compile(r'(?<= )(<=|>=|==|!=|<|>)(?= )')

def mutants_text(func_name):
    """Robust text-level mutator: swap ONE comparison operator in an otherwise
    byte-identical file. Can't corrupt collection the way ast.unparse did."""
    path = f'{B.REPO}/{SRC}'; src = open(path).read(); lines = src.split('\n')
    node = next(n for n in ast.walk(ast.parse(src))
                if isinstance(n, ast.FunctionDef) and n.name == func_name)
    out = []
    for i in range(node.lineno - 1, node.end_lineno):
        for m in _OPPAT.finditer(lines[i]):
            orig = m.group(0)
            for alt in _OPS:
                if alt == orig:
                    continue
                nl = lines[i][:m.start()] + alt + lines[i][m.end():]
                variant = lines[:]; variant[i] = nl
                out.append((f"line {i+1}: '{orig}'->'{alt}'", '\n'.join(variant)))
    return out

def setup_chunked_even():
    B.git('checkout', '-f', 'fbd5513^'); B.git('clean', '-fd', 'tests', 'more_itertools')
    _, tst = B.changed_files('fbd5513'); B.git('checkout', 'fbd5513', '--', tst)
    return tst

def patch_func(fix_old, fix_new):
    p = f'{B.REPO}/{SRC}'; txt = open(p).read()
    assert fix_old in txt, "fix anchor missing"
    open(p, 'w').write(txt.replace(fix_old, fix_new, 1))

def add_test_method(tst, after_method, method_src):
    p = f'{B.REPO}/{tst}'; src = open(p).read(); tree = ast.parse(src)
    end = None
    for n in ast.walk(tree):
        if isinstance(n, ast.FunctionDef) and n.name == after_method:
            end = n.end_lineno
    lines = src.splitlines(keepends=True)
    lines[end:end] = [method_src]
    open(p, 'w').write(''.join(lines))

def mutants_of(func_name):
    """Yield (label, mutated_full_function_source) for single mutations in func."""
    txt = open(f'{B.REPO}/{SRC}').read(); tree = ast.parse(txt)
    node = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == func_name)
    span = (node.lineno, node.end_lineno)
    targets = []
    for sub in ast.walk(node):
        if isinstance(sub, ast.Compare) and type(sub.ops[0]) in _CMP:
            for alt in _CMP[type(sub.ops[0])]:
                targets.append(('cmp', sub, alt))
        elif isinstance(sub, ast.Constant) and isinstance(sub.value, int) and not isinstance(sub.value, bool):
            for d in (sub.value + 1, sub.value - 1):
                targets.append(('const', sub, d))
    out = []
    for kind, sub, alt in targets:
        n2 = copy.deepcopy(node)
        # re-find the matching node in the copy by position
        for s2 in ast.walk(n2):
            if kind == 'cmp' and isinstance(s2, ast.Compare) and getattr(s2, 'lineno', 0) == sub.lineno and getattr(s2, 'col_offset', 0) == sub.col_offset:
                orig = type(s2.ops[0]).__name__; s2.ops[0] = alt(); lbl = f"line {sub.lineno}: {orig}->{alt.__name__}"; break
            if kind == 'const' and isinstance(s2, ast.Constant) and getattr(s2, 'lineno', 0) == sub.lineno and getattr(s2, 'col_offset', 0) == sub.col_offset and s2.value == sub.value:
                lbl = f"line {sub.lineno}: const {sub.value}->{alt}"; s2.value = alt; break
        else:
            continue
        out.append((lbl, span, ast.unparse(n2)))
    return out

def splice(span, new_func_text):
    p = f'{B.REPO}/{SRC}'; lines = open(p).read().splitlines(keepends=True)
    s, e = span[0] - 1, span[1]
    return ''.join(lines[:s]) + new_func_text + '\n' + ''.join(lines[e:])

def mutation_test(func_name, test_class, tst):
    p = f'{B.REPO}/{SRC}'; backup = open(p).read()
    base, _ = B.pytest_node(f'{tst}::{test_class}')
    if base != 0:
        return None                      # RED baseline: the fix itself fails -> reject before mutating
    survivors, killed, errored = [], 0, 0
    for lbl, full_src in mutants_text(func_name):
        open(p, 'w').write(full_src)
        try: code, _ = B.pytest_node(f'{tst}::{test_class}')
        except Exception: code = 2
        open(p, 'w').write(backup)
        if code == 0: survivors.append(lbl)      # tests still pass -> behavior unpinned
        elif code == 1: killed += 1              # a genuine test FAILURE killed it
        else: errored += 1                        # collection/other: invalid mutant, not a real kill
    return killed, len(survivors), survivors, errored

if __name__ == '__main__':
    FIX_A = ("    iterator = iter(iterable)\n\n    # Initialize a buffer to process the chunks while keeping",
             "    if n <= 0:\n        return\n    iterator = iter(iterable)\n\n    # Initialize a buffer to process the chunks while keeping")

    print("=== SCENARIO A: my WRONG blind fix (`if n <= 0: return`) vs the FULL suite ===")
    tst = setup_chunked_even(); patch_func(*FIX_A)
    res = mutation_test('chunked_even', 'ChunkedEvenTests', tst)
    if res is None:
        print("  GATE: REJECT -- baseline is RED (the fix fails test_negative_chunk_size).")
        print("  The gate never even mutates: a fix that fails its own tests isn't a candidate.\n")
    else:
        k, s, surv, e = res; print(f"  killed {k}, survived {s} {surv}")

    print("=== SCENARIO B: corrected fix (raise on n<0, matching upstream) ===")
    tst = setup_chunked_even()
    patch_func(FIX_A[0], "    if n < 0:\n        raise ValueError('n must be at least 0')\n    if n == 0:\n        return\n" + FIX_A[0])
    res = mutation_test('chunked_even', 'ChunkedEvenTests', tst)
    if res is None:
        print("  GATE: REJECT -- baseline red")
    else:
        k, s, surv, e = res
        print(f"  baseline GREEN. mutation score: {k} killed / {s} survived"
              + (f" ({e} invalid mutants discarded)" if e else ""))
        print(f"  SURVIVING mutants (behavior the suite doesn't pin down): {surv}")
        print(f"  GATE: {'ESCALATE -- ' + str(len(surv)) + ' unpinned behavior(s); review/add tests' if surv else 'AUTO-OK'}")
