"""Argot when states cannot be listed. A state is known only through questions; each question is one part. For every instruction and part, find the smallest set of parts
that decides the new value. Where no set of visible parts decides it, something unseen is at work: look for an experiment (a short instruction sequence and a question) whose
outcome supplies the missing information, and make that outcome a part. Blind: instructions, questions and answers are opaque."""
import numpy as np, itertools, math
from collections import Counter
class Lang: pass
class Abstain(Exception): pass

def decide(Pa, y, tr):
    """How well the columns Pa determine y: majority table learned on one half, scored on the other."""
    k = np.zeros(len(y), np.int64)
    for c in Pa: k = k * 64 + c
    u, ki = np.unique(k, return_inverse=True); T = np.zeros((len(u), y.max() + 1), int); np.add.at(T, (ki[tr], y[tr]), 1); g = np.where(T.sum(1) > 0, T.argmax(1), -1); return float((g[ki[~tr]] == y[~tr]).mean())

class Learner:
    def __init__(L, A, seed, n=3000, ok=.985, say=print): L.A, L.g, L.n, L.ok, L.say = A, np.random.default_rng(seed), n, ok, say; L.K = A.NI; L.tests = []; L.val = [dict() for _ in range(A.NQ)]
    def thoughts(L, n):
        """Real thoughts: random beginnings, then up to five random instructions."""
        A, g = L.A, L.g; S = A.w.starts(n, g); v = A.start(S); m = g.integers(0, 6, n)
        for k in range(5):
            w = np.where(m > k)[0]
            if len(w): v[w] = A.go(v[w], g.integers(0, L.K, (len(w), 1)))
        return v
    def see(L, v):
        """The parts of a thought: answers to the questions, then outcomes of the experiments."""
        a = L.A.answers(v); C = [a[:, q] for q in range(a.shape[1])]
        for ops, q in L.tests: C.append(L.A.answers(L.A.go(v, np.tile(ops, (len(v), 1))), [q])[:, 0])
        while len(L.val) < len(C): L.val.append({})
        return np.stack([np.array([d.setdefault(int(x), len(d)) for x in c]) for c, d in zip(C, L.val)], 1)
    def tidy(L, X):
        """Answers given in under half a percent of cases are slips, not values of a part."""
        for f in range(X.shape[1]):
            c = np.bincount(X[:, f]); X = X[c[X[:, f]] >= .005 * len(X)]
        return X
    def parents(L, X, y, f, most=2):
        """Smallest deciding set, itself first. Returns (parts, score)."""
        n = len(y); tr = np.arange(n) % 2 == 0; best = ((), decide([], y, tr))
        if best[1] >= L.ok: return best
        for size in range(1, most + 1):
            r = [(P, decide([X[:, p] for p in P], y, tr)) for P in itertools.combinations(range(X.shape[1]), size)]; b = max(r, key=lambda t: (t[1], f in t[0]))
            if b[1] > best[1]: best = b
            if best[1] >= L.ok: return best
        return best
    def study(L):
        """Do every instruction to the same thoughts; record parts before and after."""
        v = L.thoughts(L.n); L.v = v; L.X = L.see(v); L.Y = [L.see(L.A.go(v, np.full((len(v), 1), i))) for i in range(L.K)]; L.rule = {}; bad = []
        L.slip = float(np.median([(L.Y[i][:, f] != L.X[:, f]).mean() for i in range(L.K) for f in range(L.X.shape[1])])); L.ok = 1 - max(.005, 3 * L.slip + .003)     # most instructions leave most parts alone, so the median change is slips
        for i in range(L.K):
            for f in range(L.X.shape[1]):
                y = L.Y[i][:, f]; same = (y == L.X[:, f]).mean(); P, s = ((f,), same) if same >= L.ok else L.parents(L.X, y, f); L.rule[i, f] = (P, s)
                if s < L.ok: bad.append((s, i, f))
        return sorted(bad)
    def hunt(L, i, f, pop=120):
        """Find an experiment that tells the surprising cases of (instruction i, part f) from ordinary ones that look the same. It must have two outcomes over thoughts in
        general, so that it can serve as a part of every state, not only of the surprising ones."""
        P = L.rule[i, f][0]; X, y, v = L.X, L.Y[i][:, f], L.v; k = np.zeros(len(y), np.int64)
        for p in P: k = k * 64 + X[:, p]
        u, ki = np.unique(k, return_inverse=True); T = np.zeros((len(u), y.max() + 1), int); np.add.at(T, (ki, y), 1); odd = T.argmax(1)[ki] != y; many = np.bincount(ki[odd], minlength=len(u)) >= 3
        A = np.where(odd & many[ki])[0][:60]; B = np.where(~odd & many[ki])[0]; B = L.g.permutation(B)[:len(A)]
        if len(A) < 8 or len(B) < 8: return None
        S = np.concatenate([A, B, L.g.integers(0, len(y), pop)]); lab = np.r_[np.ones(len(A), int), np.zeros(len(B), int)]; m, z = len(lab), len(S); R = []
        def grade(V, pre):
            """V: thoughts after each prefix, (len(pre) * z, d). Finish each with instruction i and the question about part f."""
            O = L.A.answers(L.A.go(V, np.full((len(V), 1), i)), [f])[:, 0].reshape(len(pre), z)
            for ops, o in zip(pre, O):
                o = np.unique(o, return_inverse=True)[1]; c = np.sort(np.bincount(o, minlength=2))
                if c[:-2].sum() > .03 * z: continue
                top = np.bincount(o[:m], weights=lab, minlength=o.max() + 1); al = np.bincount(o[:m], minlength=o.max() + 1); R.append((round(float(np.maximum(top, al - top).sum() / m), 3), -len(ops) - 1, ops + (i,)))
        ex = lambda V, reps: L.A.go(V.repeat(L.K, *([1] * (V.ndim - 1))) if hasattr(V, 'repeat_interleave') else np.tile(V, (L.K, 1)), np.repeat(np.arange(L.K), len(V))[:, None])
        V1 = ex(v[S], 1); P1 = [(j,) for j in range(L.K)]; grade(V1, P1); good = lambda: R and max(R)[0] >= .97
        if not good():
            V2 = ex(V1, 1); P2 = [(a, b) for b in range(L.K) for a in range(L.K)]; grade(V2, P2)
            if not good():                                                    # three steps: only a random sample of openings
                k = L.g.permutation(len(P2))[:80]; idx = np.concatenate([np.arange(q * z, (q + 1) * z) for q in k]); W = V2[idx]; W3 = ex(W, 1); grade(W3, [P2[q] + (c,) for c in range(L.K) for q in k])
        if not R: return None
        b = max(R); L.say('   best experiment', b, 'surprises', len(A)); return (np.array(b[2]), f) if b[0] >= .93 else None
    def learn(L, rounds=4):
        for r in range(rounds):
            bad = L.study(); L.say('round', r, 'slip', round(L.slip, 4), 'tolerance', round(1 - L.ok, 4), 'parts', L.X.shape[1], 'unexplained', [(L.A.w.I[i][0] if hasattr(L.A, 'w') else i, f, round(s, 3)) for s, i, f in bad][:8])
            if not bad: break
            t = None
            for s, i, f in bad[:4]:
                if f >= L.A.NQ: continue
                t = L.hunt(i, f)
                if t: break
            if not t: break
            L.tests.append(t)
        X = Lang(); X.L, X.nf, X.unexplained = L, L.X.shape[1], bad; X.size = [len({int(a) for a in L.tidy(L.X)[:, f]}) for f in range(X.nf)]; X.rule = L.rule; X.table = {}
        for (i, f), (P, s) in L.rule.items():
            shape = [len(L.val[p]) for p in P]; T = np.zeros(shape + [len(L.val[f])], int)
            for x in (L.X,): np.add.at(T, tuple(x[:, p] for p in P) + (L.Y[i][:, f],), 1)
            X.table[i, f] = np.where(T.sum(-1) > 0, T.argmax(-1), -1)
        real = [np.bincount(L.X[:, f], minlength=len(L.val[f])) >= .005 * len(L.X) for f in range(X.nf)]      # after round 10: a stray answer must not stop "leaves this alone" from being seen
        X.keeps = {(i, f): P == (f,) and all(int(X.table[i, f][a]) in (a, -1) for a in range(len(X.table[i, f])) if real[f][a]) for (i, f), (P, s) in L.rule.items()}
        return X
def words(X, A, n=4000):
    """Which word in the opening sentence goes with which value of which part? Kept only if the word is present exactly when the value is."""
    L = X.L; S = A.w.starts(n, L.g); W = A.text(S).numpy(); Y = L.see(A.start(S)); M = {}
    for f in range(X.nf):
        for val in np.unique(Y[:, f]):
            y = Y[:, f] == val
            if y.mean() > .98: M[f, 'always'] = int(val); continue
            if y.sum() < 20: continue
            for t in np.unique(W[y][0]):
                p = (W == t).any(1)
                if (p == y).mean() >= .995: M[f, int(t)] = int(val); break
    X.word = M; return M
def read_start(X, W):
    o = -np.ones((len(W), X.nf), int)
    for (f, t), val in X.word.items():
        if t == 'always': o[:, f] = np.where(o[:, f] < 0, val, o[:, f])
        else: o[(W == t).any(1), f] = val
    return o
def step(X, S, i):
    o = S.copy()
    for k in np.unique(i):
        m = np.where(i == k)[0]
        for f in range(X.nf):
            if X.keeps[k, f]: continue
            P = X.rule[k, f][0]; T = X.table[k, f]; bad = np.zeros(len(m), bool)
            for p in P: bad |= S[m, p] < 0
            o[m, f] = np.where(bad, -1, T[tuple(np.maximum(S[m, p], 0) for p in P)] if P else T)
    return o
def shorten(X, ops, live0):
    """Liveness, as in an ordinary compiler: walk back from the parts that matter and drop every instruction none of them depends on."""
    live, keep = set(live0), []
    for i in reversed(ops):
        W = [f for f in range(X.nf) if not X.keeps[int(i), f]]; hit = [f for f in W if f in live]
        if not hit: continue
        keep.append(int(i)); live = (live - set(hit)) | {p for f in hit for p in X.rule[int(i), f][0]}
    return keep[::-1]
class Planner:
    """Goal in, program out: breadth-first search inside the learned language. The model is not consulted."""
    def __init__(p, X):
        p.X = X; p.sz = [max(X.table[i, f].max() for i in range(X.L.K)) + 1 for f in range(X.nf)]; p.sz = [max(a, len(X.L.val[f])) for f, a in enumerate(p.sz)]; p.mul = np.cumprod([1] + p.sz[:-1]); N = int(np.prod(p.sz)); S = np.stack(np.unravel_index(np.arange(N), p.sz, order='F'), 1); p.S = S; p.nx = np.zeros((N, X.L.K), np.int64)
        for i in range(X.L.K): o = step(X, S, np.full(N, i)); c = (o * p.mul).sum(1); p.nx[:, i] = np.where((o < 0).any(1), -1, c)
    def code(p, s): return int((np.array(s) * p.mul).sum())
    def plan(p, s, goal, most=14):
        """goal: {part: value}. Shortest instruction list, or None."""
        ok = np.ones(len(p.S), bool)
        for f, v in goal.items(): ok &= p.S[:, f] == v
        s = p.code(s); seen = np.full(len(p.S), -2); via = np.full(len(p.S), -1); seen[s] = -1; fr = np.array([s])
        for d in range(most + 1):
            hit = fr[ok[fr]]
            if len(hit):
                x, o = hit[0], []
                while seen[x] >= 0: o.append(int(via[x])); x = seen[x]
                return o[::-1]
            nx = p.nx[fr].ravel(); src = np.repeat(fr, p.X.L.K); act = np.tile(np.arange(p.X.L.K), len(fr)); g = nx >= 0; nx, src, act = nx[g], src[g], act[g]; nx, u = np.unique(nx, return_index=True); new = seen[nx] == -2; seen[nx[new]] = src[u][new]; via[nx[new]] = act[u][new]; fr = nx[new]
            if not len(fr): return None
        return None
