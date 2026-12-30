"""Argot extraction when a thought is not a number. Nothing here knows the text is about rooms or things, that a state has parts, or what any sentence means.
Input: sentences (opaque strings), questions (opaque strings), the model's thoughts, the model's own answer tokens."""
import random, math, numpy as np, torch, itertools
from collections import Counter, defaultdict
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
class Abstain(Exception): pass
class Lang: pass
SAME = .75

def extract(W, seed, n_bank=1200, n_state=900, ctx=1, say=print, shuffle=False):
    """W: the model wrapped with W.draw(r) -> problem, W.run(problems, write={slot: vectors}, stop=slot) -> (thoughts n x 3 x d, answer tokens), W.NI, W.NQ."""
    r = random.Random(seed); X = Lang(); bank = [W.draw(r) for _ in range(n_bank)]; L, ans = W.run(bank)
    # does thought k drive what follows? swap it between problems with the same later sentences and question
    P = [W.draw(r) for _ in range(200)]; Q = [(p[0], b[1][:1] + p[1][1:], p[2]) for p, b in zip(P, bank)]; lq, _ = W.run(Q, stop=0); base = W.run(P)[1]; moved = float((W.run(P, {0: L[:200, 0]})[1] != base).mean()); X.moved = moved; say('answers moved by swapping thought 1', round(moved, 3))
    if moved < .3: raise Abstain(f'swapping thoughts moves only {moved:.0%} of answers')
    # probes: endings (two sentences and a question) whose answers vary most over a pilot of thoughts; every question is represented
    cand = [W.draw(r) for _ in range(150)]; pil = W.probe(cand, L[:60, 0]); X.probes = []
    ent = [-sum((c / 60) * math.log(c / 60) for c in Counter(pil[:, j].tolist()).values()) for j in range(150)]
    for q in range(W.NQ): X.probes += sorted([j for j in range(150) if cand[j][2] == q], key=lambda j: -ent[j])[:14]
    X.probes = [cand[j] for j in X.probes]; T = L[:n_state, 0]
    if shuffle: T = T[torch.randperm(n_state, generator=torch.Generator().manual_seed(0))]
    sig = W.probe(X.probes, T); lead = []; th = X.threshold = X_same(sig)
    for i in range(n_state):
        if not lead or (sig[lead] == sig[i]).mean(1).max() < th: lead.append(i)
    cons = [sig[i] for i in lead]
    for _ in range(4):
        ag = np.stack([(sig == c).mean(1) for c in cons], 1); lab = ag.argmax(1); size = np.bincount(lab, minlength=len(cons)); u = []
        for c in np.argsort(-size, kind='stable'):
            if size[c] < 4: continue
            v = np.array([Counter(sig[lab == c, q].tolist()).most_common(1)[0][0] for q in range(sig.shape[1])])
            if not u or max((v == w).mean() for w in u) < th: u.append(v)
        if not u: raise Abstain('no behaviour repeats: thoughts do not fall into states')
        cons = u
    ag = np.stack([(sig == c).mean(1) for c in cons], 1); lab = np.where(ag.max(1) >= th, ag.argmax(1), -1); N = X.N = len(cons); X.cons = np.array(cons); X.stray = float((lab < 0).mean()); X.fidelity = float(ag.max(1).mean()); say('threshold', round(th, 3), 'states', N, 'stray', round(X.stray, 3), 'agreement with own class', round(X.fidelity, 3))
    if N < 2: raise Abstain('only one state')
    # the reader is fitted on one half of the labelled thoughts and must work on the other half
    ok = np.where(lab >= 0)[0]; a, b = ok[::2], ok[1::2]; f = lambda i: LinearDiscriminantAnalysis(solver='lsqr', shrinkage='auto').fit(T[torch.tensor(i)].numpy(), lab[i])
    X.reader_ok = float((f(a).predict(T[torch.tensor(b)].numpy()) == lab[b]).mean()); say('reader on unseen thoughts', round(X.reader_ok, 3))
    if X.reader_ok < .7: raise Abstain(f'states cannot be recognised when they reappear ({X.reader_ok:.0%})')
    clf = f(ok); X.read = lambda h: clf.predict(h.numpy()); X.rep = torch.stack([T[max(np.where(lab == z)[0], key=lambda i: ag[i, z])] for z in range(N)])
    # the same state may look different in thought 2, so its reader is fitted on thought 2, labelled again by consequence (written into slot 0)
    lab2 = np.where((ag2 := np.stack([(W.probe(X.probes, L[:n_state, 1]) == c).mean(1) for c in cons], 1)).max(1) >= th, ag2.argmax(1), -1); X.cross = float((lab2 >= 0).mean()); ok2 = np.where(lab2 >= 0)[0]; clf2 = LinearDiscriminantAnalysis(solver='lsqr', shrinkage='auto').fit(L[ok2, 1].numpy(), lab2[ok2]); X.read2 = lambda h: clf2.predict(h.numpy()); say('thought 2 understood in thought 1\'s place', round(X.cross, 3))
    def by_effect(V):
        """Name a thought by what it causes, in the same probes that defined the states. Slower than the reader, but nothing depends on how a thought looks."""
        ag = np.concatenate([np.stack([(g == c).mean(1) for c in cons], 1) for g in np.array_split(W.probe(X.probes, V), max(1, len(V) // 2000))]); return np.where(ag.max(1) >= th, ag.argmax(1), -1)
    X.by_effect = by_effect
    def measure(cells, n):
        pr, w = [], []
        for z, i in cells:
            for _ in range(n): p = W.draw(r); pr.append((p[0], (p[1][0], i, p[1][2]), p[2])); w.append(z)
        return by_effect(W.run(pr, {0: X.rep[w]}, stop=1)[0][:, 1]).reshape(len(cells), n)
    cells = [(z, i) for z in range(N) for i in range(W.NI)]; V = measure(cells, ctx); D = np.array([Counter(v.tolist()).most_common(1)[0][0] for v in V]).reshape(N, W.NI); sure = np.array([Counter(v.tolist()).most_common(1)[0][1] for v in V]).reshape(N, W.NI) == ctx
    s1, s2 = by_effect(L[:, 0]), by_effect(L[:, 1]); bad = {tuple(c) for c in np.argwhere(~sure)} | {(int(s1[q]), p[1][1]) for q, p in enumerate(bank) if D[s1[q], p[1][1]] != s2[q]}; bad = sorted((int(a), int(b)) for a, b in bad)
    X.D0 = D.copy()
    if bad:
        for c, v in zip(bad, measure(bad, 9)): D[c] = Counter(v.tolist()).most_common(1)[0][0]
    X.D = D; X.suspect = len(bad); X.changed = int((D != X.D0).sum()); say('transitions', D.shape, 'rechecked', len(bad), 'changed', X.changed)
    # what each state answers to each question: voted through the table from ordinary runs
    O = [[Counter() for _ in range(W.NQ)] for _ in range(N)]
    for q, p in enumerate(bank): O[D[s2[q], p[1][2]]][p[2]][int(ans[q])] += 1
    for z in range(N):
        for q, p in enumerate(X.probes): O[D[D[z, p[1][1]], p[1][2]]][p[2]][int(cons[z][q])] += 1
    X.out = np.array([[c.most_common(1)[0][0] if c else -1 for c in row] for row in O])
    # starting descriptions are opaque too: each one is the state that explains what followed it
    E = defaultdict(list)
    for q, p in enumerate(bank): E[p[0]].append((p[1][0], s1[q]))
    X.entry = {s: int(np.argmax([sum(D[e, i] == z for i, z in v) for e in range(N)])) for s, v in E.items()}; X.entry_ok = float(np.mean([D[X.entry[p[0]], p[1][0]] == s1[q] for q, p in enumerate(bank)])); say('entry', round(X.entry_ok, 3)); return X

def X_same(sig, n=400):
    """The line between 'same state' and 'different state' is put in the widest empty gap of the pairwise agreements, looking between 60% and 100%."""
    A = (sig[:n, None] == sig[None, :n]).mean(-1)[np.triu_indices(min(n, len(sig)), 1)]; h = np.unique(np.round(np.concatenate([A[(A > .6)], [.6, 1.]]), 6)); g = np.diff(h); i = len(g) - 1 - int(np.argmax(g[::-1])); return float((h[i] + h[i + 1]) / 2)
def predict(X, P):
    o = []
    for s, ops, q in P:
        z = X.entry.get(s, -1)
        for i in ops: z = X.D[z, i] if z >= 0 else -1
        o.append(int(X.out[z, q]) if z >= 0 else -1)
    return np.array(o)

# ---------- structure: does a state have parts? ----------
def fields(X):
    """Each question splits the states into groups that answer it alike. If the groups together pin down every state, a state is a record with one field per question."""
    F = [np.unique(X.out[:, q], return_inverse=True)[1] for q in range(X.out.shape[1])]; joint = len({tuple(f[z] for f in F) for z in range(X.N)}); return F, dict(states=X.N, field_sizes=[int(f.max() + 1) for f in F], distinct_records=joint)
def signature(X, F, tol=.02):
    """For every instruction and field: does it change the field, and which fields does the new value depend on? Depends on nothing but itself, on another field, or on nothing at all (set to a constant)."""
    S = []
    for i in range(X.D.shape[1]):
        row = []
        for f in F:
            new = f[X.D[:, i]]; keep = (new == f).mean(); const = Counter(new.tolist()).most_common(1)[0][1] / X.N
            own = sum(Counter(new[f == v].tolist()).most_common(1)[0][1] for v in range(f.max() + 1)) / X.N
            row.append('keeps' if keep >= 1 - tol else 'sets' if const >= 1 - tol else 'maps' if own >= 1 - tol else 'depends on the other')
        S.append(row)
    return S

# ---------- programs ----------
def fn(D, ops):
    f = np.arange(len(D))
    for i in ops: f = D[f, i]
    return f
class Optimiser:
    """Rewrites a program into a shorter one with the same effect on every state: any window that equals a shorter known sequence is replaced, until nothing changes."""
    def __init__(o, D, reach=2):
        o.D = D; o.best = {}; o.K = D.shape[1]
        for n in range(reach + 1):
            for w in itertools.product(range(o.K), repeat=n): o.best.setdefault(fn(D, w).tobytes(), w)
    def __call__(o, ops, width=8):
        ops = list(ops); again = True
        while again:
            again = False
            for a in range(len(ops)):                                     # an instruction whose removal changes nothing is dead code
                if a < len(ops) and (fn(o.D, ops) == fn(o.D, ops[:a] + ops[a + 1:])).all(): del ops[a]; again = True; break
            if again: continue
            for w in range(min(width, len(ops)), 1, -1):
                for a in range(len(ops) - w + 1):
                    b = o.best.get(fn(o.D, ops[a:a + w]).tobytes())
                    if b is not None and len(b) < w: ops[a:a + w] = b; again = True; break
                if again: break
        return tuple(ops)
def dictionary(XA, XB):
    """Translate states of one agent into states of another by what they answer. No shared training is assumed."""
    ix = {tuple(o): z for z, o in enumerate(XB.out)}; return np.array([ix.get(tuple(o), -1) for o in XA.out])
