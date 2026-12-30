"""usage: round4.py MODEL MODE(dev|confirm) EXTRACT_SEED TEST_SEED OUT SCALE"""
import sys, json, pickle, os; from score import *; import frames as FR
name, MODE, EX, SEED, OUT, SC = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], float(sys.argv[6])
M = LM(name); pk = OUT + '.pkl'; J = dict(model=name, mode=MODE, extraction_seed=EX, test_seed=SEED); save = lambda: json.dump(J, open(OUT + '.json', 'w'), indent=1)
def show(k): print(k, json.dumps(J[k])[:1500], flush=True); save()
if os.path.exists(pk): X = pickle.load(open(pk, 'rb'))
else: X = extract(M, EX); pickle.dump(X, open(pk, 'wb'))
D = algebra(X.D); E = entry(X, D); r = random.Random(SEED); o = X.out
J['language'] = dict(registers=X.reg, states=X.N, distinct_names=len(set(o.tolist())), numbers_1_60=sum(v in o for v in range(1, 61)), before=cells(X, X.D), after=cells(X, D), entry_right=[int(sum(o[z] == a for a, z in E.items())), len(E)], seconds=round(X.time)); show('language')
cal = calibrate(M, X, D, E, r); width = 2 if cal[2] >= cal[1] ** 2 else 1; prefer = 2 if width == 2 and cal[2] >= cal[1] else 1; ch = {w: cal[w] ** (1 / w) for w in cal}; cw = max(ch, key=ch.get); J['calibration'] = dict(agreement=cal, compiler_width=width, preferred=prefer, chain_width=cw); show('calibration'); C = Compiler(D, width, prefer); J['write'] = {}
for ln in (8, 16, 32):
    n = int(200 * SC); S_, B = [], []
    while len(S_) < n:
        s = v = r.randint(1, HI); ops = []
        while len(ops) < ln:
            i = r.choice([k for k in range(ADD) if INSTR[k][1] <= 9]); u = TF(*INSTR[i], v)
            if 0 < u <= HI: v = u; ops.append(i)
        S_.append(s); B.append(ops)
    g = np.array([gold(s, p) for s, p in zip(S_, B)]); c, used = execute(M, C, E, S_, B); J['write'][ln] = dict(compiled=wil((c == g).sum(), n), problems=round(float(used.mean()), 2), chain_best=wil((chain(M, S_, B, cw) == g).sum(), n), chain_problems=math.ceil(ln / cw), whole=wil((M.go([ptext(p) for p in zip(S_, B)])[1] == g).sum(), n)); show('write')
