"""Score Amendment 29 (CoLaR on SVAMP). usage: analyze_a29.py heldout|dev   |  analyze_a29.py a28  (development: A28's GSM8k rows)."""
import sys, json, math, os, random, collections
mode = sys.argv[1] if len(sys.argv) > 1 else 'heldout'
for p in ('/home/claude/colar', '/home/claude/svamp_round', '/home/claude/a20', '/home/claude/codi_gpt2', '/home/claude/codi_real'): sys.path.append(p)
import audit as A, audit9 as G, route_score as RS, monitor_stats_v2 as MS, svamp_data as SD, distractor as DS
HERE = '/home/claude/a29'
if mode == 'a28':
    rows = json.load(open('/home/claude/colar/a28_heldout_rows.json')); df, _ = A.load_data(); AF = '/home/claude/colar/a28_heldout_answers.json'
else:
    rows = json.load(open(f'{HERE}/a29_{mode}_rows.json')); df = SD.frame(); AF = f'{HERE}/a29_{mode}_answers.json'
ANS = json.load(open(AF)) if os.path.exists(AF) else {}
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
for r in rows: assert bool(r['correct']) == A.close(ANS[str(r['problem'])], A.gold_of(df, r['problem'])), r['problem']
cor = [r for r in rows if r['correct']]; wr = [r for r in rows if not r['correct']]
R = dict(mode=mode, n=len(rows), accuracy=rate(len(cor), len(rows)), mean_thoughts=round(sum(r['n_lat'] for r in rows) / len(rows), 2))
tR = [(r, v, c) for r in cor for v in r['values'] for c in v['candidates'] if c['tierR']]
g = {}
for r, v, c in tR: g.setdefault((r['problem'], v['value'], tuple(c['own_carriers'])), set()).add(tuple(c['cls']))
R['identified'] = rate(sum(len(s) == 1 for s in g.values()), len(g))
dt = [c['decoy'] for _, _, c in tR if c['decoy']['testable']]; R['decoys_rejected'] = rate(sum(not d['tierR'] for d in dt), len(dt))
tC = [(r, v, c) for r, v, c in tR if c['tierC']]
R['problems_tierC'] = rate(len({r['problem'] for r, _, _ in tC}), len(cor))
sc = [(r, v, c) for r, v, c in tC if c['concept'] is not None]
def lits(r):
    st = A.parse_program(df.answer[r['problem']]); return DS.ref_literals(st) if st else []
R['concept'] = rate(sum(c['concept'] for _, _, c in sc), len(sc))
R['concept_operand_aware'] = rate(sum(bool(c['concept']) or any(A.close(v['value'], l) for l in lits(r)) for r, v, c in sc), len(sc))
units = {}
for r in rows:
    q = df.question[r['problem']]; L = lits(r)
    for v in r['values']:
        tr = None
        for c in v['candidates']:
            if not (c['tierR'] and c.get('tierC')): continue
            tr = tr or RS.trees('a11', q, v['value']); ops = [l[1] for l in G.leaves(tr[c['expr']]) if l[0] == 'q']
            u = units.setdefault((r['problem'], v['value'], tuple(c['own_carriers'])), dict(correct=r['correct'], dis=False))
            u['dis'] |= any(not any(A.close(o, l) for l in L) for o in ops)
W = [u for u in units.values() if not u['correct']]; Rt = [u for u in units.values() if u['correct']]
a_, c_ = sum(u['dis'] for u in W), sum(u['dis'] for u in Rt)
R['distractor_wrong'] = rate(a_, len(W)); R['distractor_right'] = rate(c_, len(Rt)); R['distractor_fisher_p'] = fisher_greater(a_, len(W) - a_, c_, len(Rt) - c_)
def c1(r):
    qv = [v for _, v in G.qnumbers(df.question[r['problem']])]
    return sum(1 for v in r['values'] if any(c['tierR'] for c in v['candidates']) and not any(A.close(v['value'], x) for x in qv))
def c2(r): return c1(r) + int(any(x is not None and A.close(ANS[str(r['problem'])], x) for x in r['nums']))
def v2(r): return MS.features(r)['v2']
def strat(fn):
    gg = collections.defaultdict(lambda: ([], []))
    for r in rows: gg[MS.ref_steps(r, df)][0 if r['correct'] else 1].append(fn(r))
    num = den = 0.0
    for pos, neg in gg.values():
        a = MS.auc(pos, neg)
        if a is None: continue
        w = len(pos) * len(neg); num += a * w; den += w
    return round(num / den, 4) if den else None
for nm, fn in (('c2', c2), ('v2', v2)):
    R[f'strat_{nm}'] = strat(fn); R[f'auroc_{nm}'] = round(MS.auc([fn(r) for r in cor], [fn(r) for r in wr]), 4)
R['auroc_difficulty_occ'] = round(MS.auc([-r['n_occ'] for r in cor], [-r['n_occ'] for r in wr]), 4)
A_ = [r for r in rows if c2(r) >= 1]; B_ = [r for r in rows if c2(r) < 1]; a = sum(r['correct'] for r in A_); b = sum(r['correct'] for r in B_)
R['coverage'] = rate(len(A_), len(rows)); R['acc_answered'] = rate(a, len(A_)); R['acc_abstained'] = rate(b, len(B_))
R['selective_fisher_p'] = fisher_greater(a, len(A_) - a, b, len(B_) - b)
perm = list(range(len(rows))); random.Random(20270111).shuffle(perm)
order = sorted(range(len(rows)), key=lambda j: (rows[j]['n_occ'], perm[j])); base = [rows[j] for j in order[:len(A_)]]
R['acc_baseline'] = rate(sum(r['correct'] for r in base), len(base))
P = []
def pred(pid, text, ok, obs): P.append(dict(id=pid, text=text, verdict='confirmed' if ok else 'falsified', observed=obs))
def ge(x, t): return x['n'] > 0 and x['pct'] >= t
pred('SV1', '≥ 95% of Tier R gloss units identified', ge(R['identified'], 95), R['identified'])
pred('SV2', 'Testable constant decoys fail Tier R in ≥ 97%', ge(R['decoys_rejected'], 97), R['decoys_rejected'])
pred('SV3', 'Verified units use a distractor more often on wrong than right answers (one-sided Fisher p < 0.01)', R['distractor_fisher_p'] < 0.01,
     dict(wrong=R['distractor_wrong'], right=R['distractor_right'], p=R['distractor_fisher_p']))
pred('SV4', 'Operand-aware concept precision of scorable Tier C glosses ≥ 85%', ge(R['concept_operand_aware'], 85), R['concept_operand_aware'])
pred('SV5', "Coconut's monitor: within-stratum AUROC of c2 ≥ 0.55", R['strat_c2'] is not None and R['strat_c2'] >= 0.55, R['strat_c2'])
pred('SV6', "CODI's monitor: within-stratum AUROC of v2 ≥ 0.55", R['strat_v2'] is not None and R['strat_v2'] >= 0.55, R['strat_v2'])
pred('SV7', 'Selective answering: accuracy when c2 ≥ 1 exceeds accuracy when abstaining (one-sided Fisher p < 0.05)', R['selective_fisher_p'] < 0.05,
     dict(answered=R['acc_answered'], abstained=R['acc_abstained'], p=R['selective_fisher_p']))
R['predictions'] = P
json.dump(R, open(f'{HERE}/a29_{mode}_results.json', 'w'), indent=1)
for k, v in R.items(): print(k, v)
