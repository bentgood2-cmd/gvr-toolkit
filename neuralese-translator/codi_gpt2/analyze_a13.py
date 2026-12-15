"""Score Amendment 13 predictions N1–N7 on CODI-GPT2 rows (audit11 format) with the frozen A12 route judge."""
import gpt2_shim
import json, math, sys
sys.path.insert(0, '/home/claude/codi_real')
import route_score as RS
split = sys.argv[1] if len(sys.argv) > 1 else 'heldout'
rows = json.load(open(f'/home/claude/codi_gpt2/a13_{split}_rows.json'))
def wilson(k, n, z=1.96):
    if n == 0: return None
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round(100 * max(0.0, (c - h) / d), 2), round(100 * min(1.0, (c + h) / d), 2)]
def rate(k, n): return dict(k=int(k), n=int(n), pct=round(100 * k / n, 2) if n else None, ci=wilson(k, n))
def binom_sf(k, n, p):                                      # P(X >= k), X ~ Bin(n, p)
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))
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
json.dump(sc, open(f'/home/claude/codi_gpt2/a13_{split}_route.json', 'w'), indent=0)
def rr(xs):
    s = [x['route'] for x in xs if x['route'] is not None]
    return rate(sum(s), len(s))
miss = [x for x in sc if x['tierR'] and x['concept'] is False]
ctrl = [x for x in sc if x['refuted']]
R['route_misses'] = rr(miss); R['route_control'] = rr(ctrl)
R['route_hits'] = rr([x for x in sc if x['tierR'] and x['concept'] is True])
R['route_tierC'] = rr([x for x in sc if x['tierC']])
pc = R['route_control']['k'] / max(1, R['route_control']['n'])
R['binomial_p'] = binom_sf(R['route_misses']['k'], R['route_misses']['n'], pc) if R['route_misses']['n'] else None
acc = [x for x in sc if x['tierC'] and (x['concept'] is not None or x['route'] is not None)]
R['tierC_acceptable'] = rate(sum(bool(x['concept']) or bool(x['route']) for x in acc), len(acc))
R['misses'] = [dict(problem=x['problem'], value=x['value'], expr=x['expr'], route=x['route']) for x in miss]
P = []
def pred(pid, text, ok, obs): P.append(dict(id=pid, text=text, verdict='confirmed' if ok else 'falsified', observed=obs))
def ge(x, t): return x['n'] > 0 and x['pct'] >= t
pred('N1', '≥ 95% of Tier R gloss units identified', ge(R['identified'], 95), R['identified'])
pred('N2', 'Testable constant decoys fail Tier R in ≥ 97%', ge(R['decoys_rejected'], 97), R['decoys_rejected'])
pred('N3', 'Concept precision of scorable Tier C glosses ≥ 90%', ge(R['concept_precision_tierC'], 90), R['concept_precision_tierC'])
pred('N4', 'Tier C glosses on ≥ 25% of correctly answered problems', ge(R['problems_tierC'], 25), R['problems_tierC'])
pred('N5', 'Misses route-valid more often than the control (binomial p < 0.01, ≥ 5 misses)',
     R['route_misses']['n'] >= 5 and R['binomial_p'] is not None and R['binomial_p'] < 0.01, dict(p=R['binomial_p'], misses=R['route_misses'], control=R['route_control']))
pred('N6', '≥ 80% of reference misses are route-valid', ge(R['route_misses'], 80), R['route_misses'])
pred('N7', 'Control route-valid rate ≤ 35%', R['route_control']['n'] > 0 and R['route_control']['pct'] <= 35, R['route_control'])
R['predictions'] = P
json.dump(R, open(f'/home/claude/codi_gpt2/a13_{split}_results.json', 'w'), indent=1)
for k, v in R.items():
    if k not in ('predictions', 'misses'): print(k, v)
for p in P: print(p['id'], p['verdict'])
