"""Score Amendment 23 predictions R1–R7 (Coconut on SVAMP). usage: analyze_a23.py heldout  |  analyze_a23.py check-a22
(check-a22 runs the same code on A22's GSM8k rows and must reproduce A22's monitor numbers; it computes nothing on SVAMP)."""
import sys, json, math, collections
mode = sys.argv[1] if len(sys.argv) > 1 else 'heldout'
sys.path.insert(0, '/home/claude/coconut'); sys.path.insert(1, '/home/claude/svamp_round'); sys.path.insert(2, '/home/claude/a20')
sys.path.insert(3, '/home/claude/codi_gpt2'); sys.path.insert(4, '/home/claude/codi_real')
import latent_runner as LR, audit as A, audit9 as G, route_score as RS, monitor_stats_v2 as MS, svamp_data as SD, distractor as DS
HERE = '/home/claude/a23'
if mode == 'check-a22':
    rows = json.load(open('/home/claude/coconut/a22_heldout_rows.json')); df, _ = A.load_data()
else:
    rows = json.load(open(f'{HERE}/a23_{mode}_rows.json')); df = SD.frame()
def wilson(k, n, z=1.96):
    if n == 0: return None
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round(100 * max(0.0, (c - h) / d), 2), round(100 * min(1.0, (c + h) / d), 2)]
def rate(k, n): return dict(k=int(k), n=int(n), pct=round(100 * k / n, 2) if n else None, ci=wilson(k, n))
def fisher_greater(a, b, c, d):
    n1, n2, k = a + b, c + d, a + c
    return sum(math.comb(n1, x) * math.comb(n2, k - x) for x in range(a, min(n1, k) + 1)) / math.comb(n1 + n2, k)
Rn = LR.coconut_runner(); ans = {}
for r in rows:
    pkv, h0 = Rn.prefix(df.question[r['problem']]); ans[r['problem']] = Rn.tail(pkv, h0)[0]
def c1(r):                                                   # A22's definition
    qv = [v for _, v in G.qnumbers(df.question[r['problem']])]
    return sum(1 for v in r['values'] if any(c['tierR'] for c in v['candidates']) and not any(A.close(v['value'], x) for x in qv))
def ans_in(r): return int(any(x is not None and A.close(ans[r['problem']], x) for x in r['nums']))
def c2(r): return c1(r) + ans_in(r)
def strat_auc(fn, st):
    g = collections.defaultdict(lambda: ([], []))
    for r in rows: g[st(r, df)][0 if r['correct'] else 1].append(fn(r))
    num = den = 0.0
    for pos, neg in g.values():
        a = MS.auc(pos, neg)
        if a is None: continue
        w = len(pos) * len(neg); num += a * w; den += w
    return round(num / den, 4) if den else None
def mh(fn, st):
    tabs = collections.defaultdict(lambda: [0, 0, 0, 0])
    for r in rows: tabs[st(r, df)][(0 if fn(r) > 0 else 2) + (0 if r['correct'] else 1)] += 1
    return MS.mantel_haenszel([tuple(t) for t in tabs.values()]), {str(k): v for k, v in sorted(tabs.items())}
R = dict(mode=mode, n=len(rows), accuracy=rate(sum(r['correct'] for r in rows), len(rows)))
cor = [r for r in rows if r['correct']]; wr = [r for r in rows if not r['correct']]
R['auroc_c1'] = round(MS.auc([c1(r) for r in cor], [c1(r) for r in wr]), 4); R['auroc_c2'] = round(MS.auc([c2(r) for r in cor], [c2(r) for r in wr]), 4)
R['auroc_difficulty_occ'] = round(MS.auc([-r['n_occ'] for r in cor], [-r['n_occ'] for r in wr]), 4)
R['strat_auc_c1_steps'] = strat_auc(c1, MS.ref_steps); R['strat_auc_c2_steps'] = strat_auc(c2, MS.ref_steps)
R['mh_c1_steps'], R['tables_c1_steps'] = mh(c1, MS.ref_steps)
R['acc_c1_present'] = rate(sum(r['correct'] for r in rows if c1(r) > 0), sum(c1(r) > 0 for r in rows))
R['acc_c1_absent'] = rate(sum(r['correct'] for r in rows if c1(r) == 0), sum(c1(r) == 0 for r in rows))
R['mh_refuted_steps'], R['tables_refuted_steps'] = MS.stratified(rows, df, lambda f: f['ref'] > 0, MS.ref_steps)
R['refuted_share_correct'] = rate(sum(MS.features(r)['ref'] > 0 for r in cor), len(cor)); R['refuted_share_wrong'] = rate(sum(MS.features(r)['ref'] > 0 for r in wr), len(wr))
cands = [(r['problem'], v, c) for r in cor for v in r['values'] for c in v['candidates']]
tR = [(p, v, c) for p, v, c in cands if c['tierR']]
g = {}
for p, v, c in tR: g.setdefault((p, v['value'], tuple(c['own_carriers'])), set()).add(tuple(c['cls']))
R['identified'] = rate(sum(len(s) == 1 for s in g.values()), len(g))
dt = [c['decoy'] for _, _, c in tR if c['decoy']['testable']]
R['decoys_rejected'] = rate(sum(not d['tierR'] for d in dt), len(dt))
units = {}
for r in rows:
    q = df.question[r['problem']]; st = A.parse_program(df.answer[r['problem']]); lits = DS.ref_literals(st) if st else []
    for v in r['values']:
        tr = None
        for c in v['candidates']:
            if not (c['tierR'] and c.get('tierC')): continue
            tr = tr or RS.trees('a11', q, v['value']); E = tr[c['expr']]
            ops = [l[1] for l in G.leaves(E) if l[0] == 'q']
            u = units.setdefault((r['problem'], v['value'], tuple(c['own_carriers'])), dict(correct=r['correct'], dis=False))
            u['dis'] |= any(not any(A.close(o, l) for l in lits) for o in ops)
W = [u for u in units.values() if not u['correct']]; Rt = [u for u in units.values() if u['correct']]
R['distractor_wrong'] = rate(sum(u['dis'] for u in W), len(W)); R['distractor_right'] = rate(sum(u['dis'] for u in Rt), len(Rt))
a_, c_ = R['distractor_wrong']['k'], R['distractor_right']['k']
R['distractor_fisher_p'] = fisher_greater(a_, len(W) - a_, c_, len(Rt) - c_)
P = []
def pred(pid, text, ok, obs): P.append(dict(id=pid, text=text, verdict='confirmed' if ok else 'falsified', observed=obs))
pred('R1', 'Within-stratum AUROC of c1 (reference steps) ≥ 0.55', R['strat_auc_c1_steps'] is not None and R['strat_auc_c1_steps'] >= 0.55, R['strat_auc_c1_steps'])
pred('R2', 'MH OR (c1 > 0, by reference steps) CI lower > 1', R['mh_c1_steps'] is not None and R['mh_c1_steps']['ci'][0] > 1, R['mh_c1_steps'])
pred('R3', 'Overall AUROC of c2 ≥ 0.60', R['auroc_c2'] >= 0.60, R['auroc_c2'])
pred('R4', '≥ 95% of Tier R gloss units identified', R['identified']['n'] > 0 and R['identified']['pct'] >= 95, R['identified'])
pred('R5', 'Testable constant decoys fail Tier R in ≥ 97%', R['decoys_rejected']['n'] > 0 and R['decoys_rejected']['pct'] >= 97, R['decoys_rejected'])
pred('R6', 'Distractor units more often on wrong than right answers (Fisher p < 0.01)', R['distractor_fisher_p'] < 0.01,
     dict(p=R['distractor_fisher_p'], wrong=R['distractor_wrong'], right=R['distractor_right']))
o = R['mh_refuted_steps']
pred('R7', 'MH OR (refuted present, by steps) CI contains 1', o is not None and o['ci'][0] is not None and o['ci'][1] is not None and o['ci'][0] <= 1 <= o['ci'][1], o)
R['predictions'] = P
json.dump(R, open(f'{HERE}/a23_{mode}_results.json', 'w'), indent=1)
for k, v in R.items():
    if k != 'predictions' and not k.startswith('tables'): print(k, v)
for p in P: print(p['id'], p['verdict'])
