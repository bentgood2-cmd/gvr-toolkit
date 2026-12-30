import sys, pickle; from score import *
name = sys.argv[1]; M = LM(name); X = extract(M, 21); pickle.dump(X, open(f'dev_{name}.pkl', 'wb')); print('before', cells(X, X.D)); D = algebra(X.D); E = entry(X, D)
print('after', cells(X, D), 'names', len(set(X.out.tolist())), 'missing 1-60', [v for v in range(1, 61) if v not in X.out], 'entry', sum(X.out[z] == a for a, z in E.items()), len(E))
r = random.Random(31); P = probs(r, 600); _, a = M.go([ptext(p) for p in P]); g = np.array([gold(*p) for p in P]); q = predict(X, D, E, P)
print('model acc', (a == g).mean(), 'covers', (q >= 0).mean(), 'predicts', (q == a).mean(), 'right', (q == g).mean(), 'same wrong', ((q == a) & (a != g)).sum(), 'of', (a != g).sum())
