"""usage: round4.py MODEL MODE(dev|confirm) EXTRACT_SEED TEST_SEED OUT SCALE"""
import sys, json, pickle, os; from score import *; import frames as FR
name, MODE, EX, SEED, OUT, SC = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], float(sys.argv[6])
M = LM(name); pk = OUT + '.pkl'; J = dict(model=name, mode=MODE, extraction_seed=EX, test_seed=SEED); save = lambda: json.dump(J, open(OUT + '.json', 'w'), indent=1)
def show(k): print(k, json.dumps(J[k])[:1500], flush=True); save()
if os.path.exists(pk): X = pickle.load(open(pk, 'rb'))
else: X = extract(M, EX); pickle.dump(X, open(pk, 'wb'))
D = refine(X); E = entry(X, D); r = random.Random(SEED); o = X.out
J['language'] = dict(registers=X.reg, states=X.N, distinct_names=len(set(o.tolist())), numbers_1_60=sum(v in o for v in range(1, 61)), dropped=X.dropped, before=cells(X, X.D), after=cells(X, D), entry_right=[int(sum(o[z] == a for a, z in E.items())), len(E)], seconds=round(X.time)); show('language')
P = probs(r, int(1500 * SC)); _, a = M.go([ptext(p) for p in P]); g = np.array([gold(*p) for p in P]); q = predict(X, D, E, P); q0 = predict(X, X.D, entry(X, X.D), P); w = a != g; n = len(P)
perm = np.random.RandomState(0).permutation(X.N); qs = predict(X, np.where(D >= 0, perm[D], -1), E, P)
J['read'] = dict(model_right=wil((a == g).sum(), n), language_right=wil((q == g).sum(), n), predicts_model=wil((q == a).sum(), n), before_repair_right=wil((q0 == g).sum(), n), scrambled_right=wil((qs == g).sum(), n), covered=wil((q >= 0).sum(), n), same_wrong=wil((q[w] == a[w]).sum(), w.sum()),
    model_only=int(((a == g) & (q != g)).sum()), language_only=int(((a != g) & (q == g)).sum())); show('read')
# new wordings, learned from the model's own thoughts
fr = FR.DEV if MODE == 'dev' else FR.CONFIRM; lex = learn_lexicon(M, D, E, X, fr, r); fa = faithful(M, D, E, X, fr, lex, r); J['lexicon'] = {fr[f]['sents'][t]: dict(model_means=m, human=fr[f]['kind'][t], score=X.lex_score[(f, t)], fresh=[int(v) for v in fa.get((f, t), [0, 0])]) for (f, t), m in lex.items()}
ks = [(m, fr[f]['kind'][t]) for (f, t), m in lex.items()]; J['lexicon_summary'] = dict(faithful=wil(sum(v[0] for v in fa.values()), sum(v[1] for v in fa.values())), right=wil(sum(m == k for m, k in ks), len(ks)), wrong_meaning=sum(m is not None and m != k for m, k in ks), left_unknown=sum(m is None and k is not None for m, k in ks)); show('lexicon'); show('lexicon_summary')
Q = []
while len(Q) < int(900 * SC):
    f = r.randrange(len(fr)); av = [t for t in range(len(fr[f]['sents'])) if fr[f]['kind'][t] is not None]; s, ts, ok = r.randint(1, HI), [(r.choice(av), r.randint(2, 20)) for _ in range(3)], True; v = s
    for t, x in ts: v = TF(fr[f]['kind'][t], x, v); ok &= 0 < v <= HI
    if ok: Q.append((f, s, ts, v))
_, a = M.go([fr[f]['start'].format(a=s) + ''.join(fr[f]['sents'][t].format(x=x) for t, x in ts) + fr[f]['ask'] for f, s, ts, _ in Q]); g = np.array([v for *_, v in Q]); mp = lambda f, t, x: None if lex[(f, t)] is None else 'skip' if lex[(f, t)] == NOP else I.get((lex[(f, t)], x))
q = predict(X, D, E, [(s, [i for i in (mp(f, t, x) for t, x in ts) if i != 'skip']) for f, s, ts, _ in Q]); n = len(Q)
J['new_wordings'] = dict(model_right=wil((a == g).sum(), n), language_right=wil((q == g).sum(), n), covered=wil((q >= 0).sum(), n), predicts_model=wil((q == a).sum(), n), model_only=int(((a == g) & (q != g)).sum()), language_only=int(((a != g) & (q == g)).sum())); show('new_wordings')
# single new instructions (numbers 21-30), k examples
Rt = routes(D); res = {k: [0, 0] for k in (1, 3, 5)}
for t in (0, 1):
    for x in range(21, 31):
        A = [a for a in E if 0 < TF(t, x, a) <= HI]; r.shuffle(A); l, _ = M.go([problem(a, [BASE[t].format(x=x), sent(r.randrange(ADD)), sent(r.randrange(ADD))]) for a in A], stop=X.reg[1][0]); y = [X.link.get(int(s), -1) for s in M.show(l[:, X.reg[1][0]])]
        ex = [(E[a], b) for a, b in zip(A, y) if b >= 0]; tr = {E[a]: TF(t, x, a) for a in A}
        for k in res:
            f = learn_word(Rt, D, ex[:k]); te = [z for z in tr if z not in {e for e, _ in ex[:5]}]; res[k][0] += sum(f[z] >= 0 and o[f[z]] == tr[z] for z in te); res[k][1] += len(te)
J['learn_word_right'] = {k: wil(*v) for k, v in res.items()}; show('learn_word_right')
cal = calibrate(M, X, D, E, r); width = 2 if cal[2] >= cal[1] ** 2 else 1; prefer = 2 if width == 2 and cal[2] >= cal[1] else 1; ch = {w: cal[w] ** (1 / w) for w in cal}; cw = max(ch, key=ch.get); J['calibration'] = dict(agreement=cal, compiler_width=width, preferred=prefer, chain_width=cw); show('calibration'); C = Compiler(D, width, prefer); J['write'] = {}
for ln in (8, 16, 32):
    n = int(200 * SC); S_, B = [], []
    while len(S_) < n:
        s = v = r.randint(1, HI); ops = []
        while len(ops) < ln:
            i = r.choice([k for k in range(ADD) if INSTR[k][1] <= 9]); u = TF(*INSTR[i], v)
            if 0 < u <= HI: v = u; ops.append(i)
        S_.append(s); B.append(ops)
    g = np.array([gold(s, p) for s, p in zip(S_, B)]); c, used = execute(M, C, E, S_, B); J['write'][ln] = dict(compiled=wil((c == g).sum(), n), problems=round(float(used.mean()), 2), **{f'chain_{w}': wil((chain(M, S_, B, w) == g).sum(), n) for w in (1, 2, 3)}, whole=wil((M.go([ptext(p) for p in zip(S_, B)])[1] == g).sum(), n)); show('write')
