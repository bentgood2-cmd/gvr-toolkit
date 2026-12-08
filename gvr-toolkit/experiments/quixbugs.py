"""QuixBugs repair harness: load(), passes(), sites(), mutants(), feature extraction, and
an AST mutation generator (operators/constants/variable swaps) that fixes ~22% of bugs."""

# The engine on a REAL program-repair benchmark: QuixBugs. Each program has a one-line bug and real
# test cases (the oracle). Generator = AST mutation (richer than the toy: binary/augmented ops,
# comparisons, booleans, constants, and wrong-variable swaps). We report the true fix rate, and
# whether a verifier trained leave-one-program-out reaches the fix in fewer test-suite runs.
import ast, json, os, signal, copy, numpy as np
from code_patcher import MLP

ROOT = 'QuixBugs'
ARITH = ['Add','Sub','Mult','Div','FloorDiv','Mod','Pow','LShift','RShift','BitOr','BitXor','BitAnd']
CMP   = ['Lt','LtE','Gt','GtE','Eq','NotEq']
BOOL  = ['And','Or']
VOCAB = ARITH + CMP + BOOL + ['k+1','k-1','k->0','k->1','not+','not-','var']
VI = {t: i for i, t in enumerate(VOCAB)}; KIND = {'arith':0,'cmp':1,'bool':2,'const':3,'unary':4,'var':5}
def feat(kind, frm, to):
    v = np.zeros(len(KIND) + len(VOCAB) * 2)
    v[KIND[kind]] = 1
    if frm in VI: v[len(KIND) + VI[frm]] = 1
    if to in VI: v[len(KIND) + len(VOCAB) + VI[to]] = 1
    return v
def opn(o): return type(o).__name__

def sites(tree):
    names = sorted({n.id for n in ast.walk(tree) if isinstance(n, ast.Name)})
    S = []
    for n in ast.walk(tree):
        if isinstance(n, ast.BinOp): S.append(('arith', n))
        elif isinstance(n, ast.AugAssign): S.append(('arith', n))
        elif isinstance(n, ast.Compare) and len(n.ops) == 1: S.append(('cmp', n))
        elif isinstance(n, ast.BoolOp): S.append(('bool', n))
        elif isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not): S.append(('unary', n))
        elif isinstance(n, ast.Constant) and isinstance(n.value, int) and not isinstance(n.value, bool): S.append(('const', n))
        elif isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load): S.append(('var', n))
    return S, names

def mutants(src):
    out = []; base = ast.parse(src); S, names = sites(base)
    for i, (kind, node) in enumerate(S):
        if kind == 'arith':
            cur = opn(node.op)
            for alt in ARITH:
                if alt != cur: out.append((_ap(src, i, kind, alt), feat('arith', cur, alt)))
        elif kind == 'cmp':
            cur = opn(node.ops[0])
            for alt in CMP:
                if alt != cur: out.append((_ap(src, i, kind, alt), feat('cmp', cur, alt)))
        elif kind == 'bool':
            cur = opn(node.op); alt = [o for o in BOOL if o != cur][0]
            out.append((_ap(src, i, kind, alt), feat('bool', cur, alt)))
        elif kind == 'unary':
            out.append((_ap(src, i, kind, 'strip'), feat('unary', 'not-', 'not-')))
        elif kind == 'const':
            out.append((_ap(src, i, kind, '+1'), feat('const', None, 'k+1')))
            out.append((_ap(src, i, kind, '-1'), feat('const', None, 'k-1')))
        elif kind == 'var':
            for nm in names:
                if nm != node.id: out.append((_ap(src, i, kind, nm), feat('var', 'var', 'var')))
    return out

def _ap(src, i, kind, alt):
    t = ast.parse(src); S, _ = sites(t); _, node = S[i]
    if kind in ('arith',): node.op = getattr(ast, alt)()
    elif kind == 'cmp': node.ops[0] = getattr(ast, alt)()
    elif kind == 'bool': node.op = getattr(ast, alt)()
    elif kind == 'unary': return ast.unparse(_StripNot(id(node)).visit(t))
    elif kind == 'const': node.value += (1 if alt == '+1' else -1)
    elif kind == 'var': node.id = alt
    ast.fix_missing_locations(t); return ast.unparse(t)
class _StripNot(ast.NodeTransformer):
    def __init__(s, tid): s.tid = tid
    def visit_UnaryOp(s, n):
        s.generic_visit(n)
        return n.operand if (isinstance(n.op, ast.Not) and id(n) == s.tid) else n

class TO(Exception): pass
def _h(sig, fr): raise TO()
signal.signal(signal.SIGALRM, _h)
def passes(src, fname, tests, limit=2):
    ns = {}
    try: exec(compile(src, '<m>', 'exec'), ns)
    except Exception: return False
    f = ns.get(fname)
    if f is None: return False
    for inp, exp in tests:
        signal.setitimer(signal.ITIMER_REAL, limit)
        try:
            r = f(*copy.deepcopy(inp))
            if isinstance(r, type((x for x in []))): r = list(r)
            if r != exp: signal.setitimer(signal.ITIMER_REAL, 0); return False
        except Exception: signal.setitimer(signal.ITIMER_REAL, 0); return False
        finally: signal.setitimer(signal.ITIMER_REAL, 0)
    return True

def load():
    progs = []
    for jf in sorted(os.listdir(f'{ROOT}/json_testcases')):
        name = jf[:-5]
        try:
            tests = [tuple(json.loads(l)) for l in open(f'{ROOT}/json_testcases/{jf}') if l.strip()]
            tests = [(i if isinstance(i, list) else [i], e) for i, e in tests]
        except Exception: continue
        bp = f'{ROOT}/python_programs/{name}.py'; cp = f'{ROOT}/correct_python_programs/{name}.py'
        if not (os.path.exists(bp) and os.path.exists(cp)): continue
        buggy = _fnsrc(open(bp).read(), name); correct = _fnsrc(open(cp).read(), name)
        if buggy is None or correct is None: continue
        if not passes(correct, name, tests): continue       # harness must handle the correct version
        if passes(buggy, name, tests): continue              # and the buggy version must actually fail
        progs.append((name, buggy, tests))
    return progs
def _fnsrc(text, name):
    try:
        t = ast.parse(text)
        fns = [n for n in t.body if isinstance(n, ast.FunctionDef)]
        if not any(f.name == name for f in fns): return None
        return ast.unparse(ast.Module(body=[f for f in t.body if isinstance(f, (ast.FunctionDef, ast.Import, ast.ImportFrom))], type_ignores=[]))
    except Exception: return None

if __name__ == '__main__':
    progs = load()
    print(f'QuixBugs programs runnable by the harness (real test cases): {len(progs)}\n')
    data = []
    for name, buggy, tests in progs:
        ms = mutants(buggy)
        labeled = [(f, passes(ms_, name, tests)) for (ms_, f) in ms]
        nfix = sum(ok for _, ok in labeled)
        data.append((name, labeled, nfix))
    fixable = [d for d in data if d[2] > 0]
    print(f'repairable by mutation (a passing patch exists): {len(fixable)}/{len(progs)} = {len(fixable)/len(progs):.0%}')
    print(f'(the rest need edits outside the mutation space - the honest floor for a mutation generator)\n')
    # leave-one-program-out: does the verifier reach the fix in fewer test-suite runs?
    vr, rr = [], []
    for k, (name, labeled, nfix) in enumerate(fixable):
        X = np.array([f for j, (n2, lab, _) in enumerate(fixable) if j != k for f, _ in lab])
        y = np.array([1.0 if ok else 0.0 for j, (n2, lab, _) in enumerate(fixable) if j != k for _, ok in lab])
        V = MLP(X.shape[1], 0); V.fit(X, y)
        F = np.array([f for f, _ in labeled]); pr, _ = V.p(F); order = list(np.argsort(-pr))
        rtf = next((i + 1 for i, idx in enumerate(order) if labeled[idx][1]), len(labeled) + 1)
        N = len(labeled); K = nfix; vr.append(rtf); rr.append((N + 1) / (K + 1))
    print(f'to actually find a fix (test-suite runs), averaged over the {len(fixable)} repairable bugs:')
    print(f'  random patch order   : {np.mean(rr):.1f} runs')
    print(f'  verifier-ranked order: {np.mean(vr):.1f} runs  (verifier trained leave-one-program-out)')
    print(f'\nexamples of bugs repaired:', ', '.join(d[0] for d in fixable[:8]))
