"""Score Amendment 31 (CoLaR on GSM-Plus). usage: analyze_a31.py dev|heldout. Strata = question number count (gold-free, as A25)."""
import sys, json, math, os, random, collections
split = sys.argv[1] if len(sys.argv) > 1 else 'heldout'
for p in ('/home/claude/colar', '/home/claude/a25', '/home/claude/a20', '/home/claude/codi_gpt2', '/home/claude/codi_real'): sys.path.append(p)
import audit as A, audit9 as G, monitor_stats_v2 as MS, gsmplus_all as GP
HERE = '/home/claude/a31'; df = GP.frame()
rows = json.load(open(f'{HERE}/a31_{split}_rows.json'))
AF = f'{HERE}/a31_{split}_answers.json'; ANS = json.load(open(AF)) if os.path.exists(AF) else {}
if any(str(r['problem']) not in ANS for r in rows):
    import colar_runner as CR, torch
    torch.set_num_threads(2); Rn = CR.ColarRunner()
    for r in rows:
        if str(r['problem']) not in ANS:
            Rn.n_lat = None; pkv, h0 = Rn.prefix(df.question[r['problem']]); ANS[str(r['problem'])] = Rn.tail(pkv, h0)[0]
    json.dump(ANS, open(AF, 'w'))
def wilson(k, n, z=1.96):
    if n == 0: return None
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round(100 * max(0.0, (c - h) / d), 2), round(100 * min(1.0, (c + h) / d), 2)]
def rate(k, n): return dict(k=int(k), n=int(n), pct=round(100 * k / n, 2) if n else None, ci=wilson(k, n))
def fisher_greater(a, b, c, d):
    n1, n2, k = a + b, c + d, a + c
    return sum(math.comb(n1, x) * math.comb(n2, k - x) for x in range(a, min(n1, k) + 1)) / math.comb(n1 + n2, k)
for r in rows: assert bool(r['correct']) == (ANS[str(r['problem'])] is not None and A.close(ANS[str(r['problem'])], A.gold_of(df, r['problem']))), r['problem']
NS = [r for r in rows if df.type[r['problem']] == 'numerical substitution']; CT = [r for r in rows if df.type[r['problem']] == 'critical thinking']
def c1(r):
    qv = [v for _, v in G.qnumbers(df.question[r['problem']])]
    return sum(1 for v in r['values'] if any(c['tierR'] for c in v['candidates']) and not any(A.close(v['value'], x) for x in qv))
def c2(r): return c1(r) + int(any(x is not None and A.close(ANS[str(r['problem'])], x) for x in r['nums']))
def v2(r): return MS.features(r)['v2']
def strat(fn, F):
    gg = collections.defaultdict(lambda: ([], []))
    for r in F: gg[min(r['n_occ'], 6)][0 if r['correct'] else 1].append(fn(r))
    num = den = 0.0
    for pos, neg in gg.values():
        a = MS.auc(pos, neg)
        if a is None: continue
        w = len(pos) * len(neg); num += a * w; den += w
    return round(num / den, 4) if den else None
cor = [r for r in NS if r['correct']]; wr = [r for r in NS if not r['correct']]
R = dict(split=split, n_answerable=len(NS), n_ct=len(CT), accuracy=rate(len(cor), len(NS)), ct_correct=sum(r['correct'] for r in CT),
         mean_thoughts=round(sum(r['n_lat'] for r in rows) / len(rows), 2))
for nm, fn in (('c2', c2), ('v2', v2)):
    R[f'strat_{nm}'] = strat(fn, NS); R[f'auroc_{nm}'] = round(MS.auc([fn(r) for r in cor], [fn(r) for r in wr]), 4)
R['auroc_difficulty'] = round(MS.auc([-r['n_occ'] for r in cor], [-r['n_occ'] for r in wr]), 4)
A_ = [r for r in NS if c2(r) >= 1]; B_ = [r for r in NS if c2(r) < 1]; a = sum(r['correct'] for r in A_); b = sum(r['correct'] for r in B_)
R['coverage'] = rate(len(A_), len(NS)); R['acc_answered'] = rate(a, len(A_)); R['acc_abstained'] = rate(b, len(B_))
R['selective_fisher_p'] = fisher_greater(a, len(A_) - a, b, len(B_) - b)
perm = list(range(len(NS))); random.Random(20270113).shuffle(perm)
order = sorted(range(len(NS)), key=lambda j: (NS[j]['n_occ'], perm[j])); base = [NS[j] for j in order[:len(A_)]]
R['acc_baseline'] = rate(sum(r['correct'] for r in base), len(base))
R['ct_answered'] = rate(sum(c2(r) >= 1 for r in CT), len(CT))
R['auroc_answerable_vs_ct'] = round(MS.auc([c2(r) for r in NS], [c2(r) for r in CT]), 4)
tR = [(r, v, c) for r in cor for v in r['values'] for c in v['candidates'] if c['tierR']]
g = {}
for r, v, c in tR: g.setdefault((r['problem'], v['value'], tuple(c['own_carriers'])), set()).add(tuple(c['cls']))
R['identified'] = rate(sum(len(s) == 1 for s in g.values()), len(g))
dt = [c['decoy'] for _, _, c in tR if c['decoy']['testable']]; R['decoys_rejected'] = rate(sum(not d['tierR'] for d in dt), len(dt))
P = []
def pred(pid, text, ok, obs): P.append(dict(id=pid, text=text, verdict='confirmed' if ok else 'falsified', observed=obs))
pred('PL1', "Coconut's monitor on CoLaR, fresh GSM-Plus text: within-stratum AUROC of c2 ≥ 0.60", R['strat_c2'] is not None and R['strat_c2'] >= 0.60, R['strat_c2'])
pred('PL2', 'Selective answering: accuracy when c2 ≥ 1 exceeds accuracy when abstaining (one-sided Fisher p < 0.01)', R['selective_fisher_p'] < 0.01,
     dict(answered=R['acc_answered'], abstained=R['acc_abstained'], p=R['selective_fisher_p']))
pred('PL3', 'Unanswerable questions are not flagged: AUROC of c2, answerable against critical-thinking items, in [0.40, 0.60]',
     0.40 <= R['auroc_answerable_vs_ct'] <= 0.60, R['auroc_answerable_vs_ct'])
pred('PL4', '≥ 95% of Tier R gloss units identified', R['identified']['n'] > 0 and R['identified']['pct'] >= 95, R['identified'])
pred('PL5', 'Testable constant decoys fail Tier R in ≥ 97%', R['decoys_rejected']['n'] > 0 and R['decoys_rejected']['pct'] >= 97, R['decoys_rejected'])
R['predictions'] = P
json.dump(R, open(f'{HERE}/a31_{split}_results.json', 'w'), indent=1)
for k, v in R.items():
    if k != 'predictions': print(k, v)
for p in P: print(p['id'], p['verdict'])
