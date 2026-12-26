"""Score Amendment 21 predictions Z1–Z7 (Coconut GPT-2, GSM8k) from a21_<split>_rows.json (translate() rows, no gate)."""
import sys, json, math
split = sys.argv[1] if len(sys.argv) > 1 else 'heldout'
sys.path.insert(0, '/home/claude/coconut'); sys.path.insert(1, '/home/claude/a20'); sys.path.insert(2, '/home/claude/codi_gpt2'); sys.path.insert(3, '/home/claude/codi_real')
import audit as A, route_score as RS, monitor_stats_v2 as MS
HERE = '/home/claude/coconut'
rows = json.load(open(f'{HERE}/a21_{split}_rows.json')); df, _ = A.load_data()
def wilson(k, n, z=1.96):
    if n == 0: return None
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round(100 * max(0.0, (c - h) / d), 2), round(100 * min(1.0, (c + h) / d), 2)]
def rate(k, n): return dict(k=int(k), n=int(n), pct=round(100 * k / n, 2) if n else None, ci=wilson(k, n))
def binom_sf(k, n, p): return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))
R = dict(split=split, n=len(rows))
cor = [r for r in rows if r['correct']]
R['accuracy'] = rate(len(cor), len(rows))
cands = [(r['problem'], v, c) for r in cor for v in r['values'] for c in v['candidates']]
tR = [(p, v, c) for p, v, c in cands if c['tierR']]; tC = [x for x in tR if x[2]['tierC']]
R['tierR_glosses'] = len(tR); R['tierC_glosses'] = len(tC)
R['problems_tierC'] = rate(len({p for p, _, _ in tC}), len(cor))
def prec(xs):
    s = [c['concept'] for _, _, c in xs if c['concept'] is not None]
    return rate(sum(s), len(s))
R['concept_precision_tierC'] = prec(tC); R['concept_precision_tierR'] = prec(tR)
g = {}
for p, v, c in tR: g.setdefault((p, v['value'], tuple(c['own_carriers'])), set()).add(tuple(c['cls']))
R['identified'] = rate(sum(len(s) == 1 for s in g.values()), len(g))
dt = [c['decoy'] for _, _, c in tR if c['decoy']['testable']]
R['decoys_rejected'] = rate(sum(not d['tierR'] for d in dt), len(dt))
sc = RS.score_rows(rows, 'a11')
json.dump(sc, open(f'{HERE}/a21_{split}_route.json', 'w'), indent=0)
def rr(xs):
    s = [x['route'] for x in xs if x['route'] is not None]
    return rate(sum(s), len(s))
miss = [x for x in sc if x['tierR'] and x['concept'] is False]; ctrl = [x for x in sc if x['refuted']]
R['route_misses'] = rr(miss); R['route_control'] = rr(ctrl)
pc = R['route_control']['k'] / max(1, R['route_control']['n'])
R['binomial_p'] = binom_sf(R['route_misses']['k'], R['route_misses']['n'], pc) if R['route_misses']['n'] else None
R['misses'] = [dict(problem=x['problem'], value=x['value'], expr=x['expr'], route=x['route']) for x in miss]
F = [(MS.features(r), r['correct']) for r in rows]
R['auroc_v2'] = round(MS.auc([f['v2'] for f, c in F if c], [f['v2'] for f, c in F if not c]), 4)
R['auroc_difficulty_occ'] = round(MS.auc([-f['occ'] for f, c in F if c], [-f['occ'] for f, c in F if not c]), 4)
R['mh_refuted_steps'], R['tables_refuted_steps'] = MS.stratified(rows, df, lambda f: f['ref'] > 0, MS.ref_steps)
R['mh_verified_steps'], _ = MS.stratified(rows, df, lambda f: f['u'] > 0, MS.ref_steps)
P = []
def pred(pid, text, ok, obs): P.append(dict(id=pid, text=text, verdict='confirmed' if ok else 'falsified', observed=obs))
def ge(x, t): return x['n'] > 0 and x['pct'] >= t
pred('Z1', '≥ 95% of Tier R gloss units identified', ge(R['identified'], 95), R['identified'])
pred('Z2', 'Testable constant decoys fail Tier R in ≥ 97%', ge(R['decoys_rejected'], 97), R['decoys_rejected'])
pred('Z3', 'Concept precision of scorable Tier C glosses ≥ 80%', ge(R['concept_precision_tierC'], 80), R['concept_precision_tierC'])
pred('Z4', 'Tier C glosses on ≥ 25% of correctly answered problems', ge(R['problems_tierC'], 25), R['problems_tierC'])
pred('Z5', 'Misses route-valid more often than the control (binomial p < 0.01, ≥ 5 misses)',
     R['route_misses']['n'] >= 5 and R['binomial_p'] is not None and R['binomial_p'] < 0.01, dict(p=R['binomial_p'], misses=R['route_misses'], control=R['route_control']))
pred('Z6', 'Monitor v2 AUROC ≥ 0.60', R['auroc_v2'] >= 0.60, R['auroc_v2'])
pred('Z7', 'MH OR (refuted, by steps) CI upper < 1', R['mh_refuted_steps'] is not None and R['mh_refuted_steps']['ci'][1] is not None and R['mh_refuted_steps']['ci'][1] < 1, R['mh_refuted_steps'])
R['predictions'] = P
json.dump(R, open(f'{HERE}/a21_{split}_results.json', 'w'), indent=1)
for k, v in R.items():
    if k not in ('predictions', 'misses') and not k.startswith('tables'): print(k, v)
for p in P: print(p['id'], p['verdict'])
