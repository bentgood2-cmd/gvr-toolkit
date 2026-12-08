"""Spectrum-based fault localization (Ochiai). Mixed result: helps only with pass/fail test
contrast, underperforms random on all-failing bugs (reported as a negative)."""

# Spectrum-based fault localization (SBFL): the test suite itself says which line is buggy.
# Run each test, record the lines it executes; a line run by failing tests but not passing ones is
# suspicious (Ochiai score). Then order candidate patches by the suspiciousness of the line they
# touch. This is an ORACLE-GROUNDED ranking signal -- no learning, nothing to transfer -- aimed at
# the exact weakness QuixBugs exposed: the learned verifier could not rank patches on diverse bugs.
import ast, sys, copy, signal, math, numpy as np
from quixbugs import load, passes, sites, ARITH, CMP, BOOL

def opn(o): return type(o).__name__
def mutants_line(src):
    out = []; base = ast.parse(src); S, names = sites(base)
    for i, (kind, node) in enumerate(S):
        ln = getattr(node, 'lineno', 1)
        from quixbugs import _ap, feat
        if kind == 'arith':
            cur = opn(node.op)
            for alt in ARITH:
                if alt != cur: out.append((_ap(src, i, kind, alt), ln))
        elif kind == 'cmp':
            cur = opn(node.ops[0])
            for alt in CMP:
                if alt != cur: out.append((_ap(src, i, kind, alt), ln))
        elif kind == 'bool':
            cur = opn(node.op); alt = [o for o in BOOL if o != cur][0]; out.append((_ap(src, i, kind, alt), ln))
        elif kind == 'unary': out.append((_ap(src, i, kind, 'strip'), ln))
        elif kind == 'const':
            out.append((_ap(src, i, kind, '+1'), ln)); out.append((_ap(src, i, kind, '-1'), ln))
        elif kind == 'var':
            for nm in names:
                if nm != node.id: out.append((_ap(src, i, kind, nm), ln))
    return out

class TO(Exception): pass
def _h(s, f): raise TO()
signal.signal(signal.SIGALRM, _h)
def cover(src, fname, args, limit=2):
    executed = set(); ns = {}
    try: exec(compile(src, '<m>', 'exec'), ns); f = ns[fname]
    except Exception: return executed, None
    def tr(frame, ev, arg):
        if ev == 'line' and frame.f_code.co_filename == '<m>': executed.add(frame.f_lineno)
        return tr
    signal.setitimer(signal.ITIMER_REAL, limit)
    try:
        sys.settrace(tr); r = f(*copy.deepcopy(args))
        if isinstance(r, type((x for x in []))): r = list(r)
    except Exception: r = '<err>'
    finally: sys.settrace(None); signal.setitimer(signal.ITIMER_REAL, 0)
    return executed, r

def suspiciousness(src, fname, tests):
    ef = {}; ep = {}; nf = 0
    for inp, exp in tests:
        ex, r = cover(src, fname, inp); failed = (r != exp)
        if failed: nf += 1
        for l in ex:
            (ef if failed else ep)[l] = (ef if failed else ep).get(l, 0) + 1
    susp = {}
    for l in set(ef) | set(ep):
        f_, p_ = ef.get(l, 0), ep.get(l, 0)
        susp[l] = f_ / math.sqrt(nf * (f_ + p_)) if nf and (f_ + p_) else 0.0
    return susp

def runs_to_fix(order, fix_idx):
    return next((k + 1 for k, i in enumerate(order) if i in fix_idx), len(order) + 1)

if __name__ == '__main__':
    progs = load()
    print('Fault localization on the mutation-repairable QuixBugs bugs.\n')
    print(f'{"program":22s}{"patches":>9s}{"random":>9s}{"SBFL":>7s}{"top-line only (pool, keeps fix?)":>34s}')
    rr, sr = [], []
    for name, buggy, tests in progs:
        ms = mutants_line(buggy)
        if not ms: continue
        fix_idx = {k for k, (msrc, _) in enumerate(ms) if passes(msrc, name, tests)}
        if not fix_idx: continue                          # only the mutation-repairable ones
        susp = suspiciousness(buggy, name, tests)
        rng = np.random.default_rng(0)
        # SBFL order: by suspiciousness of each patch's line, desc; random tie-break, averaged
        sbfl_runs = []
        for seed in range(20):
            r = np.random.default_rng(seed)
            order = sorted(range(len(ms)), key=lambda i: (-susp.get(ms[i][1], 0.0), r.random()))
            sbfl_runs.append(runs_to_fix(order, fix_idx))
        N = len(ms); K = len(fix_idx); rand_exp = (N + 1) / (K + 1)
        # restrict to the single most-suspicious line
        top_line = max(susp, key=susp.get) if susp else None
        pool_top = [k for k in range(N) if ms[k][1] == top_line]
        keeps = bool(set(pool_top) & fix_idx)
        rr.append(rand_exp); sr.append(np.mean(sbfl_runs))
        print(f'{name:22s}{N:>9d}{rand_exp:>9.1f}{np.mean(sbfl_runs):>7.1f}{f"{len(pool_top)} ({'yes' if keeps else 'no'})":>34s}')
    print(f'\n{"MEAN":22s}{"":>9s}{np.mean(rr):>9.1f}{np.mean(sr):>7.1f}')
    print('\nSBFL ranks patches by how strongly the failing tests implicate their line -- an oracle signal,')
    print('not a learned one, so it needs no training and does not have to transfer across bug types.')
