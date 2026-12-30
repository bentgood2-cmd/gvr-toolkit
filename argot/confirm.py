"""Confirmatory run. usage: confirm.py NAME... Truth (true task semantics) is used only for scoring."""
import sys, json, math, time, random, numpy as np, torch
sys.path.insert(0, 'taskdefs')
from sklearn.cluster import MiniBatchKMeans
from argot_model import GPT, P, chain, sample_problem, apply as plain
from tasks_fresh import CHAINS, sec
R_='/home/claude/bentgood2-cmd/gvr-toolkit/neuralese-translator/results/'
def load(n):
    m = GPT(); m.load_state_dict(torch.load(f'models_r2/{n}.pt' if n in ('F1', 'F2') else R_ + n + '.pt')); return m.eval()
import extract as E, importlib.util as iu
_s = iu.spec_from_file_location('extract_r1', 'round1/extract.py'); E1 = iu.module_from_spec(_s); _s.loader.exec_module(E1)
from lang import *
from task_table import chain_table; from task_table2 import chain_table2; from task_table3 import chain_table3; from task_tree import chain_tree
CH = dict(model=chain, model_obf=chain, model_sig=chain, model_sigobf=chain, model_table=chain_table, model_table2=chain_table2, model_table3=chain_table3, model_tree=chain_tree, F1=CHAINS['chain'], F2=CHAINS['secret'])
torch.set_num_threads(2); torch.manual_seed(0)
def wil(k, n, z=1.96):
    k = int(k); p = k / n; d = 1 + z*z/n; c = p + z*z/(2*n); h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))
    return dict(k=k, n=n, pct=round(100*p, 2), lo=round(100*(c-h)/d, 2), hi=round(100*(c+h)/d, 2))
def table_predict(codes, codes_h, X, ans, Xh, K):
    """Same observational fit for real, shuffled and foreign codes: code after step 1 -> two instruction tables -> answer."""
    I = lambda X, k: X[:, E.SLOT[k][0]] * P + X[:, E.SLOT[k][1]]
    def fit(a, i, b, nb):
        V = np.zeros((K, 69, nb)); np.add.at(V, (a, i, b), 1); return V.argmax(-1)
    T0 = fit(codes[0], I(X, 0), codes[1], K); T1 = fit(codes[1], I(X, 1), codes[2], K)
    O = np.zeros((K, P)); np.add.at(O, (codes[2], ans), 1); O = O.argmax(-1)
    return O[T1[T0[codes_h[0], I(Xh, 0)], I(Xh, 1)]]
held = [tuple(p) for p in json.load(open('results/heldout_r2.json'))]
for name in sys.argv[1:]:
    t0 = time.time(); m = load(name); R = dict(model=name); print('==', name, flush=True); apply = sec if name == 'F2' else plain
    Lh, ah = E.run(m, held); gold = np.array([CH[name](p)[2] for p in held]); R['model_accuracy'] = wil((ah == gold).sum(), len(held))
    torch.manual_seed(99); blank = GPT().eval()
    # controls: identical fitting, different codes
    r = random.Random(4); fitp = [sample_problem(r) for _ in range(12000)]; Lf, af = E.run(m, fitp); Bf, _ = E.run(blank, fitp); Bh, _ = E.run(blank, held)
    X, Xh = np.array(fitp), np.array(held); K = 23
    def codes(A, B):
        o = [], []
        for k in range(3):
            km = MiniBatchKMeans(K, random_state=0, n_init=5, batch_size=2048).fit(A[k].numpy()); o[0].append(km.labels_); o[1].append(km.predict(B[k].numpy()))
        return o
    rc, rh = codes(Lf, Lh); g = np.random.RandomState(0)
    R['fit_real_codes'] = wil((table_predict(rc, rh, X, af, Xh, K) == ah).sum(), len(held))
    R['fit_shuffled_codes'] = wil((table_predict([g.permutation(c) for c in rc], [g.permutation(c) for c in rh], X, af, Xh, K) == ah).sum(), len(held))
    bc, bh = codes(Bf, Bh); R['fit_untrained_codes'] = wil((table_predict(bc, bh, X, af, Xh, K) == ah).sum(), len(held))
    try: E.extract(blank, verbose=False); R['untrained_model'] = 'ACCEPTED'
    except E.Abstain as e: R['untrained_model'] = f'abstained: {e}'
    try: x1 = E1.extract(m, exclude=held, verbose=False); R['round1_extractor'] = f"accepted, {x1['N']} states"
    except E1.Abstain as e: R['round1_extractor'] = f'abstained: {e}'
    try: ex = E.extract(m, exclude=held)
    except E.Abstain as e:
        R['extraction'] = f'abstained: {e}'; json.dump(R, open(f'results/r2_{name}.json', 'w'), indent=1); print(json.dumps(R, indent=1)); continue
    R['extraction'] = dict(states=ex['N'], alignment=ex['align'], symbolic_entry=ex['entry'] is not None, entry_agreement=ex['entry_ok'], conflicts=ex['conflict'])
    first = None if ex['entry'] is not None else E.read_state(ex, 0, Lh[0]); pr = E.predict(ex, held, first)
    R['language_predicts_model'] = wil((pr == ah).sum(), len(held)); w = ah != gold
    if w.sum(): R['predicts_model_when_model_wrong'] = wil((pr[w] == ah[w]).sum(), int(w.sum())); R['language_correct_when_model_wrong'] = wil((pr[w] == gold[w]).sum(), int(w.sum()))
    L = Language(ex); R['primitives'] = {k: list(v) for k, v in L.prims.items()}; R['bits'] = [round(L.bits), round(L.raw_bits)]; R['closure'] = len(L.closure)
    ok = [i for i in range(69) if iname(i) != '*0']; r = random.Random(20270201); R['write'] = {}
    for n in (3, 6, 12, 24, 48):
        P_ = [[r.choice(ok) for _ in range(n)] for _ in range(1000)]; xs = [r.randrange(P) for _ in P_]
        def T(p, x):
            for i in p: x = apply(INSTR[i][0], x, INSTR[i][1])
            return x
        g_ = np.array([T(p, x) for p, x in zip(P_, xs)]); good = np_ = 0
        nat = [L.compile([('f', '', L.surface[i]) for i in p]) for p in P_]; one = [i for i, c in enumerate(nat) if len(c) == 1]; many = [i for i, c in enumerate(nat) if len(c) != 1]
        if one: a = L.pass_(m, [L.by_print[xs[i]] for i in one], [nat[i][0][1:] for i in one]); good += int((a == g_[one]).sum()); np_ += len(one)
        for i in many: a, c = L.execute(m, nat[i], [xs[i]]); good += int(a[0] == g_[i]); np_ += c[0]
        tc, calls = text_chain(L, m, P_, xs, load=ex['entry'] is None)
        R['write'][n] = dict(compiled=wil(good, 1000), compiled_passes=round(np_ / 1000, 2), latent_cpu=wil((np.array(latent_cpu(L, m, P_, xs)) == g_).sum(), 1000), latent_cpu_passes=n,
                             text_chain=wil((np.array(tc) == g_).sum(), 1000), text_chain_passes=calls)
    # branching programs, outside any single native instruction pair
    B = []; 
    for _ in range(200):
        k = r.randint(2, 4); c = r.randrange(P); i, j, q = (r.choice(ok) for _ in range(3)); B.append((k, c, i, j, q))
    good = tot = passes = 0
    for k, c, i, j, q in B:
        tr = L.parse(f'repeat {k} {{ when {c} {{ {iname(i)} }} else {{ {iname(j)} {iname(q)} }} }}'); code = L.compile(tr); xs = list(range(P))
        A = lambda i, x: apply(INSTR[i][0], x, INSTR[i][1])
        def T(x):
            for _ in range(k): x = A(i, x) if x == c else A(q, A(j, x))
            return x
        a, n = L.execute(m, code, xs); good += sum(u == T(x) for u, x in zip(a, xs)); tot += P; passes += sum(n)
    R['branching'] = wil(good, tot); R['branching_mean_passes'] = round(passes / tot, 2); R['seconds'] = round(time.time() - t0)
    json.dump(R, open(f'results/r2_{name}.json', 'w'), indent=1); print(json.dumps({k: v for k, v in R.items() if k != 'primitives'} | {'primitives': list(R['primitives'])}, indent=1), flush=True)
