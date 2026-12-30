"""Development check: the self-repair rule applied to the round-2 toy tables."""
import sys, pickle, numpy as np; sys.path.insert(0, '..')
from argot_model import apply; from tasks_fresh import sec; import lang
from xc import algebra
for n, f in (('F1', apply), ('F2', sec)):
    L = pickle.load(open(f'../languages/{n}.pkl', 'rb')); o = L.out; T = lambda D: sum(o[D[s, i]] != f(lang.INSTR[i][0], int(o[s]), lang.INSTR[i][1]) for s in range(23) for i in range(69))
    D = algebra(L.D, say=lambda *a: None); ex = dict(L.ex, D=D); print(n, 'wrong cells', T(L.D), '->', T(D), 'undefined', (D < 0).sum(), 'reachable functions', len(L.closure), '->', len(lang.Language(ex).closure) if (D >= 0).all() else None)
