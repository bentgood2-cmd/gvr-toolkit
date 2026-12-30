import sys, json, pickle, math, functools
from xc import *
F = {'+': lambda v, x: v + x, '-': lambda v, x: v - x, '*': lambda v, x: v * x}
MODE, SEED, EX, OUT, SCALE = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], float(sys.argv[5])
def wil(k, n, z=1.96):
    k, n = int(k), int(n)
    if not n: return None
    p = k/n; d = 1+z*z/n; c = p+z*z/(2*n); h = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)); return dict(k=k, n=n, pct=round(100*p, 2), lo=round(100*(c-h)/d, 2), hi=round(100*(c+h)/d, 2))
_go = go
def go(M, t, *a, **k): return _go(M, t, *a, **{'bs': 24 if max(map(len, t)) > 600 else 192, **k})     # resume: small batches for long text
M = load(); R_ = dict(mode=MODE, extraction_seed=EX, test_seed=SEED); r = random.Random(SEED)
def save(): json.dump(R_, open(OUT, 'w'), indent=1)
if MODE == 'dev': X = pickle.load(open('dev5.pkl', 'rb'))
else:
    X = pickle.load(open('r3.pkl', 'rb'))                       # resume: the language extracted in the frozen run
D = algebra(X.D); o = X.out; R = routes(D); byp = {int(v): z for z, v in enumerate(o)}
def cells(D):
    T = np.array([[F[a](int(o[z]), x) for a, x in INSTR] for z in range(X.N)]); d = D >= 0; ok = np.where(d, o[D] == T, False); return dict(right=int(ok.sum()), wrong=int((d & ~ok).sum()), missing=int((~d & np.isin(T, o)).sum()))
R_['language'] = dict(states=X.N, distinct_names=len(set(o.tolist())), stray=X.stray, link_purity=X.link_pure, entry_right=[sum(int(o[z]) == a for a, z in X.entry.items()), len(X.entry)], cells_before=cells(X.D), cells_after=cells(D))
S, c, raw = invent(D); T = [D[:, i] for i in range(NI)]; w = spell_all([T[i] for i in S], T, X.N)
R_['primitives'] = [iname(i) for i in S]; R_['bits'] = [round(c), round(raw)]; R_['spelling'] = {iname(i): ' '.join(iname(S[g]) for g in q) if q is not None else None for i, q in enumerate(w)}
def gold(a, ops): return functools.reduce(lambda v, q: F[q[0]](v, q[1]), ops, a)
def inside(a, ops):
    for q in ops:
        a = F[q[0]](a, q[1])
        if not 0 < a <= HI: return False
    return True
save(); print(json.dumps(R_)[:900], flush=True)
# READ
n = int(1500 * SCALE); P = []
while len(P) < n:
    p = draw(r)
    if inside(*p): P.append(p)
g = np.array([gold(*p) for p in P]); q = predict(X, D, P); q0 = predict(X, X.D, P); sh = np.random.RandomState(0); Ds = np.where(D >= 0, sh.permutation(X.N)[D], -1); qs = predict(X, Ds, P)
for nm, W in (('same_wording', DEV), ('new_wording', NEW)):
    _, a = go(M, [text(*p, r, W) for p in P]); w_ = a != g
    R_['read_' + nm] = dict(model_accuracy=wil((a == g).sum(), n), language_predicts_model=wil((q == a).sum(), n), before_algebra=wil((q0 == a).sum(), n), scrambled_table=wil((qs == a).sum(), n),
        language_right=wil((q == g).sum(), n), covered=wil((q >= 0).sum(), n), same_wrong_answer=wil((q[w_] == a[w_]).sum(), w_.sum()))
    save(); print(nm, R_['read_' + nm], flush=True)
# WRITE: long programs of small steps
R_['write'] = {}
for ln in (4, 8, 16, 32):
    n = int(300 * SCALE); Q = []
    while len(Q) < n:
        v = a = r.randint(1, HI); ops = []
        while len(ops) < ln:
            q = INSTR[r.choice([k for k in range(38) if INSTR[k][1] <= 9])]; u = F[q[0]](v, q[1])
            if 0 < u <= HI: v = u; ops.append(q)
        Q.append((a, ops, None))
    g = np.array([gold(a, z) for a, z, _ in Q])
    comp_, used = execute(M, X, D, R, [a for a, *_ in Q], [z for _, z, _ in Q], r)
    _, direct = go(M, [text(a, z, r) for a, z, _ in Q]); v = [a for a, *_ in Q]
    for t in range(0, ln, 3):
        u = go(M, [text(max(v[i], 0), Q[i][1][t:t + 3], r) for i in range(n)])[1]; v = [int(z) for z in u]
    z = np.array([X.entry[a] for a, *_ in Q]); alive = np.ones(n, bool)                     # one instruction per pass, thought to thought
    for t in range(ln):
        pr = []
        for i in range(n): b = draw(r); pr.append(text(b[0], [b[1][0], Q[i][1][t], b[1][2]], r))
        l, _ = go(M, pr, {0: X.rep[z]}, stop=2); y = np.array([X.link.get(int(s), -1) for s in token(M, l[:, 2])]); alive &= y >= 0; z = np.where(y >= 0, y, 0)
    R_['write'][ln] = dict(compiled=wil((comp_ == g).sum(), n), compiled_problems=round(float(used.mean()), 2), direct=wil((direct == g).sum(), n), text_chain=wil((np.array(v) == g).sum(), n), text_chain_problems=math.ceil(ln / 3), latent_cpu=wil(((o[z] == g) & alive).sum(), n))
    save(); print(ln, R_['write'][ln], flush=True)
# LEARN new instructions the language has never seen
new = [(s, x) for s in '+-' for x in range(21, 31)]; res = {1: [0, 0, 0], 2: [0, 0, 0], 3: [0, 0, 0]}
for s, x in new:
    A = [a for a in range(1, HI + 1) if 0 < F[s](a, x) <= HI]; r.shuffle(A); l, _ = go(M, [text(a, [(s, x), INSTR[r.randrange(38)], INSTR[r.randrange(38)]], r) for a in A], stop=0)
    y = [X.link.get(int(t), -1) for t in token(M, l[:, 0])]; pr = [(X.entry[a], b) for a, b in zip(A, y) if b >= 0]
    for K in res:
        f = learn_word(R, D, pr[:K]); te = pr[3:]; res[K][0] += sum(int(f[a] == b) for a, b in te); res[K][1] += len(te); res[K][2] += sum(int(f[a] >= 0) for a, b in te)
R_['learn'] = {K: dict(matches_model=wil(v[0], v[1]), answered=wil(v[2], v[1])) for K, v in res.items()}; save(); print(R_['learn'], flush=True)
