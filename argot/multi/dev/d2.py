import sys; from score import *
for name, A in (('codi', [0]), ('coconut', [1]), ('coconut', [0, 1])):
    M = LM(name); r = random.Random(4)
    for ln in (2, 3):
        P = [draw(r, ln) for _ in range(300)]; L, a = M.go([ptext(p) for p in P]); v = np.array([TF(*INSTR[p[1][0]], p[0]) for p in P]); s = M.show(L[:, A[-1]])
        c = [draw(r, ln) for _ in range(24)]; c = [(p[0], [p[1][0]] + [min(i, 37) for i in p[1][1:]]) for p in c]; k = [i for i in range(300) if s[i] == v[i] and 0 < v[i] <= 60][:60]
        S = M.probe([ptext(p) for p in c], L[k, A[0]] if len(A) == 1 else L[k, A[1]], A); W = np.array([[gold(v[i], p[1][1:]) for p in c] for i in k]); g = W > 0
        ag = (S[:, None] == S[None]).mean(-1); same = v[k][:, None] == v[k][None]; off = ~np.eye(len(k), dtype=bool)
        print(name, A, 'ops', ln, 'shown right', (s == v).mean().round(2), 'probe right (in range)', (S == W)[g].mean().round(2), 'agree same', ag[same & off].mean().round(2), 'diff mean/99%', ag[~same].mean().round(3), np.quantile(ag[~same], .99).round(2), '-1 share', (S == -1).mean().round(2), 'by probe', (S == W).mean(0).round(1).tolist())
