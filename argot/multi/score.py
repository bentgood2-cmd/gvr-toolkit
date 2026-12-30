"""Scoring only: true arithmetic lives here and nowhere in xc4.py."""
import functools, math
from xc4 import *
def TF(t, x, v): return v + x if t == 0 else v - x if t == 1 else v * x if t == 2 else v
def gold(a, ops): return functools.reduce(lambda v, i: TF(*INSTR[i], v), ops, a)
def inside(a, ops):
    for i in ops:
        a = TF(*INSTR[i], a)
        if not 0 < a <= HI: return False
    return True
def cells(X, D):
    o = X.out; T = np.array([[TF(t, x, int(o[z])) for t, x in INSTR] for z in range(X.N)]); d = D >= 0; ok = np.where(d, o[D] == T, False); return dict(right=int(ok.sum()), wrong=int((d & ~ok).sum()), missing=int((~d & np.isin(T, o)).sum()))
def probs(r, n, ln=3, small=False):
    P = []
    while len(P) < n:
        p = draw(r, ln)
        if inside(*p): P.append(p)
    return P
def wil(k, n, z=1.96):
    k, n = int(k), int(n)
    if not n: return None
    p = k/n; d = 1+z*z/n; c = p+z*z/(2*n); h = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)); return dict(k=k, n=n, pct=round(100*p, 2), lo=round(100*(c-h)/d, 2), hi=round(100*(c+h)/d, 2))
