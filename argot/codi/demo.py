"""python3 demo.py 12 "+5 -3 +9 -8 +4 +4 -6 +7"   run an Argot program on CODI-GPT2 (single steps + and - 2-20, * 2-4; values 1-60)"""
import sys, pickle
from xc import *
X = pickle.load(open('r3.pkl', 'rb')); D = algebra(X.D, say=lambda *a: None); R = routes(D); M = load(); r = random.Random(0)
a = int(sys.argv[1]); prog = []
for w in sys.argv[2].split():
    if len(w) < 2 or w[0] not in '+-*' or not w[1:].isdigit() or (w[0], int(w[1:])) not in I: raise SystemExit(f'unknown instruction {w!r}')
    prog.append((w[0], int(w[1:])))
if a not in X.entry: raise SystemExit('start value must be 1-60')
v, rest, n = a, prog, 0
while rest:
    if v not in X.entry: raise SystemExit(f'the model printed {v}, which the language has no entry for')
    k, u = compile_(R, D, [I[p] for p in rest], X.entry[v])
    if k is None: k, u = (I[rest[0]],), 1
    q = text(v, [INSTR[i] for i in k], r); L, s = go(M, [q]); print(f'{u} instructions -> {" ".join(iname(i) for i in k)}\n  {q}\n  thoughts show {token(M, L[0])[[0, 2, 4]].tolist() and [M[2].decode([int(t)]).strip() for t in token(M, L[0])[[0, 2, 4]]]}; model prints {s[0]}'); v, rest, n = int(s[0]), rest[u:], n + 1
print(f'result {v}, {n} word problem{"s" if n > 1 else ""} for {len(prog)} instructions')
