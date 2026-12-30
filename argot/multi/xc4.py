"""Argot extraction, version 4. Works on any LM in lm.py. New since version 3:
- it finds for itself which thoughts are registers;
- instructions are raw sentences: one wording each, no shared labels, and the extractor never sees an operator;
- new wordings are learned from examples of what they do to a thought (learn_template);
- states missing from the first sample are looked for again where the table points outside itself."""
import random, math, time, numpy as np, torch
from collections import Counter, defaultdict
from lm import LM, N_LAT, C, load_file
HI, SAME = 60, .5
START, ASK = 'Sam has {a} marbles.', ' How many marbles does Sam have now?'
BASE = [' He buys {x} more marbles.', ' He gives away {x} marbles.', ' His marble collection then grows to {x} times its size.']   # three opaque templates
INSTR = [(t, x) for t in (0, 1) for x in range(2, 21)] + [(2, x) for x in (2, 3, 4)]; I = {i: k for k, i in enumerate(INSTR)}; NI = len(INSTR); ADD = 38
def sent(i): return BASE[INSTR[i][0]].format(x=INSTR[i][1])
def problem(a, sents, start=START, ask=ASK): return start.format(a=a) + ''.join(sents) + ask
def draw(r, n=3): return r.randint(1, HI), [r.randrange(ADD) if r.random() < .93 else r.randrange(ADD, NI) for _ in range(n)]
def ptext(p): return problem(p[0], [sent(i) for i in p[1]])
def comp(f, g): return np.where(f >= 0, g[f], -1)
class Abstain(Exception): pass
class Lang: pass

def registers(M, r, n=160, say=print):
    """Which thoughts are registers, and after which sentence. A thought belongs to step j if what it shows survives redrawing every sentence after
    j but not sentence j itself, and it is a register if swapping it alone moves the answer. Uses shown tokens and answers only."""
    P = [draw(r) for _ in range(n)]; L, a = M.go([ptext(p) for p in P]); S = np.stack([M.show(L[:, k]) for k in range(N_LAT)])
    same = []
    for j in range(3):                                                # redraw sentence j and everything after it
        Q = [(p[0], p[1][:j] + draw(r)[1][j:]) for p in P]; l, _ = M.go([ptext(q) for q in Q]); same.append([(M.show(l[:, k]) == S[k])[S[k] >= 0].mean() if (S[k] >= 0).any() else 0 for k in range(N_LAT)])
    same.append([1.] * N_LAT); same = np.array(same); shown = (S >= 0).mean(1); pi = np.roll(np.arange(n), 1); T = [ptext(p) for p in P]
    out = {1: [], 2: []}
    for k in range(N_LAT):
        if shown[k] < .5: continue
        for j in (1, 2):
            if same[j][k] >= .4 and same[j][k] - same[j - 1][k] >= .35: out[j].append(k)     # a jump, not a fixed level: weaker models drift more
    if not out[1] or not out[2]: raise Abstain(f'no registers found {out}')
    move = {j: float((M.go(T, {k: L[pi, k] for k in out[j]})[1] != a).mean()) for j in out}; say('registers', out, 'answers moved by a swap', move)
    for j in out:                                                     # copies: keep them all unless one thought does the job alone
        one = {k: float((M.go(T, {k: L[pi, k]})[1] != a).mean()) for k in out[j]}; top = max(one, key=one.get)
        if len(out[j]) > 1 and one[top] >= .9 * move[j]: out[j] = [top]
    say('registers kept', out)
    if min(move.values()) < .5: raise Abstain('thoughts that look like registers do not drive the answer')
    return out, move

def extract(M, seed, n_bank=1500, n_state=1000, n_probe=12, ctx=3, say=print, shuffle=False):
    r = random.Random(seed); t0 = time.time(); X = Lang(); X.reg, X.move = registers(M, r, say=say); A, B = X.reg[1], X.reg[2]; a0, b0 = A[0], B[0]
    bank = [draw(r) for _ in range(n_bank)]; L, ans = M.go([ptext(p) for p in bank]); s1, s2 = M.show(L[:, a0]), M.show(L[:, b0])
    # probes: problems whose answers depend most on the thought
    cand = [draw(r, 2 + j % 2) for j in range(64)]; ct = [ptext(p) for p in cand]; pilot = np.concatenate([M.probe(ct[f:f + 32], L[:30, a0], A) for f in (0, 32)], 1)
    if len(set(pilot.ravel().tolist())) < 10: raise Abstain('answers do not depend on the thoughts')
    live = np.argsort([-len(set(pilot[:, j]) - {-1}) for j in range(64)], kind='stable')[:n_probe]; probes = [cand[j] for j in live]; pt = [ct[j] for j in live]
    T = L[:n_state, a0]; tt = s1[:n_state]
    if shuffle: T = T[torch.randperm(len(T), generator=torch.Generator().manual_seed(0))]
    def classes(sig, tt, T):
        lead = []
        for i in range(len(sig)):
            if not lead or (sig[lead] == sig[i]).mean(1).max() < SAME: lead.append(i)
        cons = sig[lead]
        for _ in range(3):
            ag = np.stack([(sig == c).mean(1) for c in cons], 1); lab = np.where(ag.max(1) >= SAME, ag.argmax(1), -1); size = np.bincount(lab[lab >= 0], minlength=len(cons)); u = []
            for c in np.argsort(-size, kind='stable'):
                if size[c] < 3: continue
                v = np.array([np.bincount(sig[lab == c, q] + 1).argmax() - 1 for q in range(n_probe)])
                if not u or max((v == w).mean() for w in u) < SAME: u.append(v)
            if len(u) < 10: raise Abstain(f'only {len(u)} repeatable states')
            cons = u
        ag = np.stack([(sig == c).mean(1) for c in cons], 1); lab = np.where(ag.max(1) >= SAME, ag.argmax(1), -1); votes = defaultdict(Counter)
        for t, z in zip(tt, lab):
            if z >= 0 and t >= 0: votes[int(t)][int(z)] += 1
        link = {t: c.most_common(1)[0][0] for t, c in votes.items() if c.most_common(1)[0][1] >= 2 and c.most_common(1)[0][1] >= .6 * sum(c.values())}
        # a token shown often but never tied to a state: the model may continue unreliably from it. Pool its thoughts and accept the majority behaviour
        # as a state if they agree with it better than chance and it is not the behaviour of an existing state.
        for t in sorted({int(t) for t in tt if t >= 0} - set(link)):
            w = np.where(tt == t)[0]
            if len(w) < 4: continue
            v = np.array([np.bincount(sig[w, q] + 1).argmax() - 1 for q in range(n_probe)]); m = (sig[w] == v).mean(1)
            if m.mean() >= .35 and max((v == c).mean() for c in cons) < SAME: z = len(cons); cons.append(v); ag = np.concatenate([ag, (sig == v).mean(1)[:, None]], 1); lab = lab.copy(); lab[w] = z; link[t] = z; votes[t] = Counter({z: len(w)}); X.pooled = getattr(X, 'pooled', 0) + 1
        # one shown token per state: keep the token the state shows most
        best = {}
        for t, z in link.items():
            if z not in best or votes[t][z] > votes[best[z]][z]: best[z] = t
        link = {t: z for z, t in best.items()}; X.states_raw = len(cons)
        if len(link) < len(cons) / 2: raise Abstain(f'{len(cons)} states, but only {len(link)} can be recognised when they appear')
        keep = sorted(link.values()); ren = {z: i for i, z in enumerate(keep)}; link = {t: ren[z] for t, z in link.items()}; inv = {i: t for t, i in link.items()}
        rep = torch.stack([T[max(np.where(lab == z)[0], key=lambda i: (tt[i] == inv[ren[z]], ag[i, z]))] for z in keep])
        X.stray = float((lab < 0).mean()); X.link_pure = sum(c.most_common(1)[0][1] for c in votes.values()) / sum(sum(c.values()) for c in votes.values())
        return [cons[z] for z in keep], link, rep
    sig = M.probe(pt, T, A); cons, link, rep = classes(sig, tt, T); say('probe lengths', [len(p[1]) for p in probes]); say('states', len(link), 'of', X.states_raw, 'stray', round(X.stray, 3), round(time.time() - t0))
    # second look: thoughts showing tokens that no state explains yet
    more = [i for i in range(n_state, n_bank) if s1[i] >= 0 and int(s1[i]) not in link] + ([] if shuffle else [i for i in range(n_bank) if s2[i] >= 0 and int(s2[i]) not in link])
    src = [(L[i, a0], s1[i]) if q < sum(1 for i in range(n_state, n_bank) if s1[i] >= 0 and int(s1[i]) not in link) else (L[i, b0], s2[i]) for q, i in enumerate(more)][:400]
    if src and not shuffle:
        T = torch.cat([T, torch.stack([x for x, _ in src])]); tt = np.concatenate([tt, [t for _, t in src]]); sig = np.concatenate([sig, M.probe(pt, T[-len(src):], A)]); cons, link, rep = classes(sig, tt, T); say('second look: states', len(link), round(time.time() - t0))
    N = X.N = len(link); X.link, X.rep = link, rep; rd = lambda s: np.array([link.get(int(t), -1) for t in s])
    def measure(cells, n):
        pr, w = [], []
        for z, i in cells:
            for _ in range(n): p = draw(r); p[1][1] = i; pr.append(ptext(p)); w.append(z)
        l, _ = M.go(pr, {k: rep[w] for k in A}, stop=b0); return rd(M.show(l[:, b0])).reshape(len(cells), n)
    def vote(rows, need):
        o = []
        for row in rows: v, k = Counter(row.tolist()).most_common(1)[0]; o.append(v if k >= need * len(row) else -2)
        return np.array(o)
    cells = [(z, i) for z in range(N) for i in range(NI)]; D = vote(measure(cells, ctx), .6).reshape(N, NI); say('transitions defined', round((D >= 0).mean(), 3), round(time.time() - t0))
    if (D >= 0).mean() < .3: raise Abstain(f'instructions lead to a known state only {(D >= 0).mean():.0%} of the time')
    z1, z2 = rd(s1), rd(s2); bad = {c for c in cells if D[c] == -2}; seen = Counter()
    for q, (a, o) in enumerate(bank):
        if z1[q] >= 0 and z2[q] >= 0 and D[z1[q], o[1]] != z2[q]: seen[(int(z1[q]), o[1])] += 1
    bad = sorted(bad | set(seen)); new = vote(measure(bad, 9), .5) if bad else []; X.repaired = 0
    for c, v in zip(bad, new): X.repaired += int(D[c] != v); D[c] = v
    X.D = np.where(D < 0, -1, D); say('repair: suspect', len(bad), 'changed', X.repaired, round(time.time() - t0))
    nm = defaultdict(Counter)                                        # what the model prints for each state
    for q, (a, o) in enumerate(probes):
        for z in range(N):
            f = X.D[z, o[1]]; f = X.D[f, o[2]] if f >= 0 and len(o) > 2 else f
            if f >= 0: nm[int(f)][int(cons[z][q])] += 1
    for q, (a, o) in enumerate(bank):                                # and in ordinary runs
        f = X.D[z2[q], o[2]] if z2[q] >= 0 else -1
        if f >= 0: nm[int(f)][int(ans[q])] += 1
    X.out = np.array([nm[z].most_common(1)[0][0] if nm[z] else -1 for z in range(N)])
    X.raw_entry = [(a, o[0], int(z1[q])) for q, (a, o) in enumerate(bank) if z1[q] >= 0]; X.time = time.time() - t0; say('done', round(X.time)); return X

def algebra(D0, rounds=8, pmin=.5, nmin=12, own=4., share=.5, say=print):
    """Self-repair. Any two-instruction route j then k that has behaved like instruction i is a witness for every cell of i, weighted by the log-odds of
    its record. The original measurement stays a witness in every round, so repairs cannot drift away from the data. No majority: the cell is blank."""
    D = D0.copy(); N, K = D.shape; prev = None
    for q in range(rounds):
        V = np.zeros((N, K, N)); z0, i0 = np.where(D0 >= 0); V[z0, i0, D0[z0, i0]] += own
        for j in range(K):
            for k in range(K):
                h = comp(D[:, j], D[:, k]); z = np.where(h >= 0)[0]
                if len(z) < nmin: continue
                o = (h >= 0)[:, None] & (D >= 0); n = o.sum(0); g = ((h[:, None] == D) & o).sum(0); p = (g + .5) / (n + 1)
                for i in np.where((n >= nmin) & (p > pmin))[0]:
                    if i not in (j, k): V[z, i, h[z]] += math.log(p[i] / (1 - p[i]))
        tot, top = V.sum(-1), V.max(-1); new = np.where((tot > 0) & (top >= share * tot), V.argmax(-1), -1)
        ch = int((new != D).sum()); say('algebra', q, 'changed', ch); D = new
        if ch == 0 or (prev is not None and ch >= prev and q > 3): break
        prev = ch
    return D
def confirmed(D0, D):
    """For each state, the share of its measured transitions that the rest of the table, after self-repair, agrees with."""
    m = D0 >= 0; return ((D0 == D) & m).sum(1) / np.maximum(1, D0.shape[1])
def refine(X, need=.2, say=print):
    """Self-repair, drop states whose own measurements the repaired table does not bear out, and repair again without them. Dropped rows and columns go blank."""
    D0 = X.D.copy(); D = algebra(D0, say=say)
    for _ in range(4):
        live = (D0 >= 0).any(1); weak = live & (confirmed(D0, D) < need)
        if not weak.any(): break
        D0[weak] = -1; D0[np.isin(D0, np.where(weak)[0])] = -1; D = algebra(D0, say=say); say('dropped', int(weak.sum()), 'states')
    dead = ~(D0 >= 0).any(1); D[dead] = -1; D[np.isin(D, np.where(dead)[0])] = -1; X.dropped = int(dead.sum()); return D
def entry(X, D):
    """The state each starting number behaves like, voted after self-repair."""
    E = {}
    for a in range(1, HI + 1):
        ex = [(i, z) for b, i, z in X.raw_entry if b == a]
        if ex: sc = np.array([sum(D[e, i] == z for i, z in ex) for e in range(X.N)]); E[a] = int(sc.argmax()) if sc.max() >= max(2, .4 * len(ex)) else -1
    return {a: z for a, z in E.items() if z >= 0}

# ---------- learning new wordings ----------
NOP = 3
def learn_lexicon(M, D, E, X, frames, r, K=12, need=.5):
    """frames: [{start, ask, sents: [templates with one number]}]. For each new sentence: K problems that open with it; read register 1; ask which known
    sentence, used with the same number from the same start, leaves the same thought. NOP: the thought instead shows the effect of the sentence after it.
    Returns {(frame, template): 0, 1, 2, NOP or None}. None = no known meaning explains it, so the language will not answer problems that use it."""
    jobs = []
    for f, fr in enumerate(frames):
        for t in range(len(fr['sents'])):
            for _ in range(K):
                u = r.randrange(len(fr['sents'])); u2 = r.randrange(len(fr['sents'])); a, x, y, w = r.choice(sorted(E)), r.randint(2, 20), r.randint(2, 20), r.randint(2, 20); jobs.append((f, t, a, x, u, y, fr['start'].format(a=a) + fr['sents'][t].format(x=x) + fr['sents'][u].format(x=y) + fr['sents'][u2].format(x=w) + fr['ask']))
    a0 = X.reg[1][0]; L, _ = M.go([j[-1] for j in jobs], stop=a0); z = [X.link.get(int(t), -1) for t in M.show(L[:, a0])]
    lex = {(f, t): None for f, fr in enumerate(frames) for t in range(len(fr['sents']))}; X.lex_score = {}
    eff = lambda e, t, x: e if t == NOP else D[e, I[(t, x)]] if (t, x) in I else -1
    for sweep in range(3):                                            # later sweeps know more neighbours, which is what lets NOP be recognised
        new = {}
        for key in lex:
            sc = np.zeros(4); n = 0
            for q, (f, t, a, x, u, y, _) in enumerate(jobs):
                if (f, t) != key: continue
                n += 1
                if z[q] < 0: continue
                for m in range(3): sc[m] += eff(E[a], m, x) == z[q]
                nx = lex[(f, u)]; sc[NOP] += nx is not None and nx != NOP and eff(E[a], nx, y) == z[q]
            o = np.argsort(-sc, kind='stable'); X.lex_score[key] = sc.tolist(); new[key] = int(o[0]) if sc[o[0]] >= max(2, need * n) and sc[o[0]] > sc[o[1]] else None
        if new == lex: break
        lex = new
    return lex
def faithful(M, D, E, X, frames, lex, r, K=20):
    """Fresh check of each learned meaning against the model's own thoughts: how often does the thought after the sentence match what the meaning says?"""
    jobs = []
    for (f, t), m in lex.items():
        fr = frames[f]
        for _ in range(K if m is not None else 0):
            u = [q for q in range(len(fr['sents'])) if lex[(f, q)] in (0, 1)]; u = r.choice(u) if u else t; a, x, y = r.choice(sorted(E)), r.randint(2, 20), r.randint(2, 20)
            w = D[E[a], I[(lex[(f, u)], y)]] if m == NOP and lex[(f, u)] in (0, 1) else D[E[a], I[(m, x)]] if (m, x) in I else -1
            if w >= 0: jobs.append(((f, t), int(w), fr['start'].format(a=a) + fr['sents'][t].format(x=x) + fr['sents'][u].format(x=y) + fr['sents'][r.randrange(len(fr['sents']))].format(x=r.randint(2, 20)) + fr['ask']))
    if not jobs: return {}
    a0 = X.reg[1][0]; S = M.show(M.go([j[2] for j in jobs], stop=a0)[0][:, a0]); o = defaultdict(lambda: [0, 0])
    for (k, w, _), s in zip(jobs, S): o[k][0] += X.link.get(int(s), -1) == w; o[k][1] += 1
    return dict(o)
def predict(X, D, E, probs):
    o = []
    for a, ops in probs:
        z = E.get(a, -1)
        for i in ops: z = D[z, i] if z >= 0 and i is not None else (-1 if i is None else z)
        o.append(int(X.out[z]) if z >= 0 else -1)
    return np.array(o)
def routes(D):
    R = {(i,): D[:, i] for i in range(D.shape[1])}; R.update({(i, j): comp(D[:, i], D[:, j]) for i in range(D.shape[1]) for j in range(D.shape[1])}); return R
def learn_word(R, D, ex):
    """A single new instruction from (before, after) pairs. Routes are weighted by how many examples they explain, so one misread example cannot veto."""
    if not ex: return -np.ones(len(D), int)
    G = np.stack(list(R.values())); hit = sum((G[:, a] == b).astype(int) for a, b in ex); best = hit.max()
    if best == 0: return -np.ones(len(D), int)
    V = np.zeros((len(D), len(D)), int)
    for g in G[hit == best]: z = np.where(g >= 0)[0]; V[z, g[z]] += 1
    return np.where(V.sum(1) > 0, V.argmax(1), -1)

class Compiler:
    """Folds a program into the shortest sentence sequence the language says is equivalent. width: sentences per word problem the model handles best."""
    def __init__(c, D, width, prefer=1, agree=.8):
        c.D, c.width, R = D, width, routes(D); c.prefer, c.agree = prefer, agree; c.K = list(R); c.G = np.stack([R[k] for k in c.K]); c.len = np.array([len(k) for k in c.K])
    def fold(c, ops, z):
        """(sentences to run now, what is left to run afterwards)."""
        f = np.arange(len(c.D)); k, t = None, 0
        for t, i in enumerate(ops):
            f = comp(f, c.D[:, i]); o = (c.G >= 0) & (f >= 0); n = o.sum(1); ok = (n >= 8) & (((c.G == f) & o).sum(1) >= c.agree * n) & (c.G[:, z] >= 0)
            if not ok.any(): t -= 1; break
            j = np.where(ok, n - 1000 * abs(c.len - c.prefer), -10**6).argmax(); k, f = c.K[j], c.G[j]         # one sentence if one will do
        if k is None: return (ops[0],), ops[1:]
        if t == 0: k = (ops[0],)
        return k[:c.width], list(k[c.width:]) + ops[t + 1:]
def calibrate(M, X, D, E, r, n=250):
    """Sentences per problem the model handles most faithfully, judged against the language, not the truth. The gain per step is what matters for the chain."""
    acc = {}
    for w in (1, 2, 3):
        P = []
        while len(P) < n:
            p = (r.choice(sorted(E)), [r.randrange(ADD) for _ in range(w)])
            if all(predict(X, D, E, [(p[0], p[1][:q])])[0] in E for q in range(1, w + 1)): P.append(p)
        acc[w] = float((M.go([ptext(p) for p in P])[1] == predict(X, D, E, P)).mean())
    return acc
def execute(M, C, E, a, prog, cap=40):
    v, rest, used = list(a), [list(p) for p in prog], np.zeros(len(a), int)
    for _ in range(cap):
        todo = [i for i in range(len(v)) if rest[i] and v[i] in E]
        if not todo: break
        pr = []
        for i in todo:
            k, rest[i] = C.fold(rest[i], E[v[i]]); pr.append(ptext((v[i], k))); used[i] += 1
        for i, u in zip(todo, M.go(pr)[1]): v[i] = int(u)
    return np.array([x if not q else -1 for x, q in zip(v, rest)]), used
def chain(M, a, prog, w):
    """Baseline: w sentences at a time, printed answer pasted into the next problem."""
    v = list(a)
    for t in range(0, max(map(len, prog)), w): v = [int(u) for u in M.go([ptext((max(q, 0), p[t:t + w])) for q, p in zip(v, prog)])[1]]
    return np.array(v)
