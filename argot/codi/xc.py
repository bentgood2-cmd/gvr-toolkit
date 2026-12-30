"""Argot extraction for CODI-GPT2. Blind: tokens, thoughts, and the model's own answers. No arithmetic, no true values.
Thought 1 (slot 0) holds the state after the first operation, thoughts 3 and 5 (slots 2, 4) the state after the second."""
import random, math, time, numpy as np, torch, warnings, logging
warnings.filterwarnings('ignore'); logging.disable(logging.WARNING)
from collections import Counter, defaultdict
from fast import *; from words import text, DEV, NEW
INSTR = [(o, x) for o in '+-' for x in range(2, 21)] + [('*', x) for x in (2, 3, 4)]; I = {i: k for k, i in enumerate(INSTR)}; NI = len(INSTR)
HI = 60; SAME = .5
def iname(k): return f'{INSTR[k][0]}{INSTR[k][1]}'
def draw(r): return r.randint(1, HI), [r.choice(INSTR[:38]) if r.random() < .93 else r.choice(INSTR[38:]) for _ in range(3)]
@torch.no_grad()
def token(M, h): return torch.cat([M[0].lm_head(x)[:, :ORI].argmax(-1) for x in h.split(512)]).numpy()       # what a thought shows under the model's own output head
class Codi: pass
class Abstain(Exception): pass
def extract(M, seed, W=DEV, n_bank=1500, n_state=1000, n_probe=12, ctx=3, say=print, shuffle=False):
    r = random.Random(seed); t0 = time.time(); X = Codi()
    bank = [draw(r) for _ in range(n_bank)]; L, ans = go(M, [text(a, o, r, W) for a, o in bank]); tk = [token(M, L[:, 0]), token(M, L[:, 2])]
    # 1. probes: the problems whose answers depend most on the thought; chosen on a small pilot
    cand = [draw(r) for _ in range(48)]; ct = [text(a, o, r, W) for a, o in cand]; pilot = probe(M, ct, L[:24, 0], (0,))
    live = np.argsort([-len(set(pilot[:, j]) - {-1}) for j in range(48)], kind='stable')[:n_probe]; probes = [cand[j] for j in live]; pt = [ct[j] for j in live]
    if len(set(pilot.ravel().tolist())) < 10: raise Abstain('answers do not depend on the thoughts')
    # 2. states by consequence, thoughts from both slots pooled and written into slot 0
    pick = [(k, i) for i in range(n_state // 2) for k in (0, 1)]; T = torch.stack([L[i, 2 * k] for k, i in pick]); tt = np.array([tk[k][i] for k, i in pick])
    if shuffle: T = T[torch.randperm(len(T), generator=torch.Generator().manual_seed(0))]                      # control: thoughts detached from their source
    sig = probe(M, pt, T, (0,)); say('signatures', sig.shape, round(time.time() - t0))
    lead = []
    for i in range(len(sig)):
        if not lead or (sig[lead] == sig[i]).mean(1).max() < SAME: lead.append(i)
    cons = sig[lead]
    for _ in range(3):
        ag = np.stack([(sig == c).mean(1) for c in cons], 1); lab = np.where(ag.max(1) >= SAME, ag.argmax(1), -1); size = np.bincount(lab[lab >= 0], minlength=len(cons))
        cons = [np.array([np.bincount(sig[lab == c, q] + 1).argmax() - 1 for q in range(n_probe)]) for c in np.where(size >= 3)[0]]
        u = []
        for c in cons:
            if not u or max((c == v).mean() for v in u) < SAME: u.append(c)
        cons = u
    if len(cons) < 10: raise Abstain(f'only {len(cons)} repeatable states')
    ag = np.stack([(sig == c).mean(1) for c in cons], 1); lab = np.where(ag.max(1) >= SAME, ag.argmax(1), -1); N = len(cons)
    X.stray = float((lab < 0).mean()); X.fidelity = float(ag.max(1)[lab >= 0].mean())
    # 3. recognise a state from the token its thought shows; a token never tied to a state means "unknown", so nothing is forced
    link = {}; votes = defaultdict(Counter)
    for t, z in zip(tt, lab):
        if z >= 0: votes[int(t)][int(z)] += 1
    for t, c in votes.items():
        z, k = c.most_common(1)[0]
        if k >= 2 and k / sum(c.values()) >= .6: link[t] = z
    X.link = link; X.N = N; X.link_pure = sum(c.most_common(1)[0][1] for c in votes.values()) / sum(sum(c.values()) for c in votes.values())
    if len(set(link.values())) < N / 2: raise Abstain(f'{N} states, but only {len(set(link.values()))} can be recognised when they appear')
    X.rep = torch.stack([T[max(np.where(lab == z)[0], key=lambda i: (ag[i, z], link.get(int(tt[i])) == z))] for z in range(N)])
    X.read = lambda h: np.array([link.get(int(t), -1) for t in token(M, h)]); say('states', N, 'stray', round(X.stray, 3), 'token link purity', round(X.link_pure, 3), round(time.time() - t0))
    # 4. transitions: write a state, let the network take one instruction, read the next thought
    def measure(cells, n):
        pr, w = [], []
        for z, i in cells:
            for _ in range(n): a, o = draw(r); pr.append(text(a, [o[0], INSTR[i], o[2]], r, W)); w.append(z)
        l, _ = go(M, pr, {0: X.rep[w]}, stop=2); return X.read(l[:, 2]).reshape(len(cells), n)
    def vote(rows, need):
        o = []
        for row in rows: v, k = Counter(row.tolist()).most_common(1)[0]; o.append(v if k >= need * len(row) else -2)      # -1 outside the known states, -2 no majority
        return np.array(o)
    cells = [(z, i) for z in range(N) for i in range(NI)]; raw = measure(cells, ctx); D = vote(raw, .6).reshape(N, NI); X.D0 = D.copy()
    say('transitions', D.shape, 'defined', round((D >= 0).mean(), 3), 'no majority', int((D == -2).sum()), round(time.time() - t0))
    # 5. table repair: undecided cells, and cells contradicting an untouched run of the model, are measured again with more contexts
    s0, s2 = X.read(L[:, 0]), X.read(L[:, 2]); bad = {c for c in cells if D[c] == -2}
    for q, (a, o) in enumerate(bank):
        c = (s0[q], I[o[1]])
        if s0[q] >= 0 and s2[q] >= 0 and D[c] != s2[q]: bad.add((int(c[0]), c[1]))
    bad = sorted(bad); X.suspect = len(bad); X.repaired = 0
    if bad:
        new = vote(measure(bad, 9), .5)
        for c, v in zip(bad, new): X.repaired += int(D[c] != v); D[c] = v
    X.D = np.where(D < 0, -1, D); say('repair: suspect', len(bad), 'changed', X.repaired, round(time.time() - t0)); X.measure, X.vote = measure, vote
    # 6. names: what the model prints for each state, voted from the probe answers through two table steps
    nm = defaultdict(Counter)
    for q, (a, o) in enumerate(probes):
        for z in range(N):
            s = X.D[z, I[o[1]]]; s = X.D[s, I[o[2]]] if s >= 0 else -1
            if s >= 0: nm[int(s)][int(cons[z][q])] += 1
    for q, (a, o) in enumerate(bank):                                                                           # and from ordinary answers
        s = X.D[s2[q], I[o[2]]] if s2[q] >= 0 else -1
        if s >= 0: nm[int(s)][int(ans[q])] += 1
    X.out = np.array([nm[z].most_common(1)[0][0] if nm[z] else -1 for z in range(N)])
    # 7. entry: the state that behaves like each starting number
    X.entry = {}; hit = tot = 0
    for a in range(1, HI + 1):
        m = [q for q, b in enumerate(bank) if b[0] == a and s0[q] >= 0]
        if not m: continue
        i1 = [I[bank[q][1][0]] for q in m]; sc = np.array([(X.D[z, i1] == s0[m]).sum() for z in range(N)]); X.entry[a] = int(sc.argmax()); hit += sc.max(); tot += len(m)
    X.entry_ok = hit / max(1, tot); X.time = time.time() - t0; say('entry', round(X.entry_ok, 3), 'done', round(X.time)); return X
# ---------- primitives over partial functions ----------
def comp(f, g): return np.where(f >= 0, g[f], -1)                       # f then g; g[-1] is masked
def fits(w, t, need=.5):
    o = (w >= 0) & (t >= 0); return o.sum() >= max(6, need * (t >= 0).sum()) and (w[o] == t[o]).mean() >= .95
def words_of(G, N, depth=20, cap=600):
    """Shortest word for each distinct partial function the generators reach. Two words with the same effect wherever both apply are one."""
    K = [np.arange(N)]; W = [()]; fr = [0]
    for _ in range(depth):
        nx = []
        for f in fr:
            for gi, g in enumerate(G):
                h = comp(K[f], g)
                if (h >= 0).sum() < 8: continue
                A = np.stack(K); o = (A >= 0) & (h >= 0); n = o.sum(1)
                if ((n >= 6) & (((A == h) & o).sum(1) >= .95 * n)).any(): continue
                K.append(h); W.append(W[f] + (gi,)); nx.append(len(K) - 1)
                if len(K) >= cap: return K, W
        fr = nx
        if not fr: break
    return K, W
def spell_all(G, T, N):
    K, W = words_of(G, N); return [next((W[j] for j in range(len(K)) if fits(K[j], t)), None) for t in T]
def bits(G, T, N):
    tab = N * math.log2(N + 1); return len(G) * tab + sum((len(w) + 1) * math.log2(len(G) + 1) if w is not None else tab for w in spell_all(G, T, N))
def invent(D):
    """Add, swap or drop primitives while the total description gets shorter. An instruction no word can express is stored as its own table."""
    N = len(D); T = [D[:, i] for i in range(D.shape[1])]; cand = [i for i in range(len(T)) if (T[i] >= 0).sum() >= 8]; S = []; c = len(T) * N * math.log2(N + 1); raw = c
    while True:
        moves = [S + [i] for i in cand if i not in S] + [[i if s == j else s for s in S] for j in S for i in cand if i not in S] + [[s for s in S if s != j] for j in S if len(S) > 1]
        b, m = min(((bits([T[i] for i in m], T, N), m) for m in moves), key=lambda x: x[0])
        if b >= c - 1e-9: break
        S, c = m, b
    return S, c, raw
def algebra(D, rounds=3, say=print):
    """Repair from inside the language. Find pairs (j, k) that behave like instruction i wherever all are known, let every such route vote on
    every cell of i, then overwrite a cell when the routes agree, or blank it when many routes exist and they disagree. No outside knowledge."""
    D = D.copy(); N, M_ = D.shape
    for q in range(rounds):
        votes = np.zeros((N, M_, N), np.int16)
        for j in range(M_):
            for k in range(M_):
                h = comp(D[:, j], D[:, k]); o = (h >= 0)[:, None] & (D >= 0); n = o.sum(0); g = ((h[:, None] == D) & o).sum(0)
                for i in np.where((n >= 12) & (g >= .85 * n))[0]:
                    if i in (j, k): continue
                    z = np.where(h >= 0)[0]; votes[z, i, h[z]] += 1
        tot = votes.sum(-1); top = votes.max(-1); arg = votes.argmax(-1); new = D.copy()
        new[(tot >= 4) & (top >= .7 * tot)] = arg[(tot >= 4) & (top >= .7 * tot)]; new[(tot >= 4) & (top < .7 * tot)] = -1
        say('algebra round', q, 'changed', int(((new != D) & (D >= 0)).sum()), 'filled', int(((new >= 0) & (D < 0)).sum()))
        if (new == D).all(): break
        D = new
    return D
def predict(X, D, probs):
    """Interpreter only. -1 where the language has no answer."""
    o = []
    for a, ops in probs:
        z = X.entry.get(a, -1)
        for x in ops: z = D[z, I[x]] if z >= 0 else -1
        o.append(int(X.out[z]) if z >= 0 else -1)
    return np.array(o)

def routes(D):
    """Every effect reachable in one or two of the model's instructions: {(i,) or (i, j): partial function}."""
    R = {(i,): D[:, i] for i in range(D.shape[1])}; R.update({(i, j): comp(D[:, i], D[:, j]) for i in range(D.shape[1]) for j in range(D.shape[1])}); return R
def compile_(R, D, ops, z):
    """Fold a program one instruction at a time, replacing what is held so far by the pair of instructions that agrees with it on the most
    states. Folding on the replacement, not the original steps, stops the evidence shrinking as programs get longer.
    Returns (pair, instructions consumed). Fewer than all consumed means a spill: run the pair, then compile the rest from the printed value."""
    K = [k for k in R if len(k) == 2]; G = np.stack([R[k] for k in K]); f = np.arange(len(D)); k, used = None, 0
    for i in ops:
        f = comp(f, D[:, i]); o = (G >= 0) & (f >= 0); n = o.sum(1); ok = (n >= 8) & (((G == f) & o).sum(1) >= .95 * n) & (G[:, z] >= 0)
        if not ok.any(): break
        j = np.where(ok, n, -1).argmax(); f, k, used = G[j], K[j], used + 1
    return k, used
def execute(M, X, D, R, a, prog, r, W=DEV, cap=40):
    """Run programs on the network. Each round is one ordinary word problem per item; the printed number starts the next round if there was a spill."""
    v = list(a); rest = [[I[q] for q in p] for p in prog]; used = np.zeros(len(a), int)
    for _ in range(cap):
        todo = [i for i in range(len(v)) if rest[i] and v[i] in X.entry]
        if not todo: break
        pr, idx = [], []
        for i in todo:
            k, n = compile_(R, D, rest[i], X.entry[v[i]])
            if k is None: k, n = (rest[i][0],), 1                         # no pair known: run the instruction as it is
            pr.append(text(v[i], [INSTR[q] for q in k], r, W)); idx.append(i); rest[i] = rest[i][n:]; used[i] += 1
        for i, u in zip(idx, go(M, pr)[1]): v[i] = int(u)
    return np.array([x if not q else -1 for x, q in zip(v, rest)]), used
def learn_word(R, D, ex):
    """A new instruction from a few (before, after) states: every route consistent with the examples votes on every other state."""
    ok = [g for g in R.values() if all(g[a] == b for a, b in ex)]
    if not ok: return -np.ones(len(D), int)
    V = np.zeros((len(D), len(D)), int)
    for g in ok: z = np.where(g >= 0)[0]; V[z, g[z]] += 1
    return np.where(V.sum(1) > 0, V.argmax(1), -1)
