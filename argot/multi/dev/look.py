import sys, random, functools; from lm import *; from words import *
M = LM(sys.argv[1]); r = random.Random(5)
def prob(sig, hi=60):
    while 1:
        a = r.randint(1, hi); ops = [(o, r.randint(2, 20)) for o in sig]; v = [a]
        for o, x in ops: v.append(F[o](v[-1], x))
        if min(v) > 0 and max(v) <= hi: return a, ops, v[1:]
P = [prob([r.choice('+-') for _ in range(3)]) for _ in range(300)]; V = np.array([p[2] for p in P]); T = [text(a, o, r) for a, o, _ in P]
for t in T[:3]: print(repr(M.decode(t)))
L, a = M.go(T); print('acc 3-step', (a == V[:, 2]).mean().round(3))
for n, W in (('stickers', NEW[:1]), ('birds', NEW[1:])): print(n, (M.go([text(p[0], p[1], r, W) for p in P])[1] == V[:, 2]).mean().round(3))
for n in (1, 2): Q = [prob([r.choice('+-') for _ in range(n)]) for _ in range(200)]; print('acc', n, 'step', (M.go([text(p[0], p[1], r) for p in Q])[1] == np.array([p[2][-1] for p in Q])).mean())
for k in range(6): s = M.show(L[:, k]); print('thought', k, 'shows v1 v2 v3', [(s == V[:, j]).mean().round(2) for j in range(3)])
pi = np.random.RandomState(0).permutation(300); fin = lambda w, j: np.array([functools.reduce(lambda u, o: F[o[0]](u, o[1]), P[i][1][j:], w[i]) for i in range(300)])
for ks in [(0,), (1,), (2,), (0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (0, 1, 2), (1, 2, 3), (2, 3, 4), (3, 4, 5), (2, 3, 4, 5), (0, 1, 2, 3), (1, 2, 3, 4, 5), (0, 1, 2, 3, 4, 5)]:
    _, b = M.go(T, {k: L[pi, k] for k in ks}); print(ks, 'as v1', (b == fin(V[pi, 0], 1)).mean().round(2), 'as v2', (b == fin(V[pi, 1], 2)).mean().round(2), 'donor answer', (b == a[pi]).mean().round(2), 'kept', (b == a).mean().round(2))
