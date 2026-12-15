"""Score Amendment 11 predictions L1–L6 from a11_<split>_rows.json, with Wilson 95% intervals. Writes a11_<split>_results.json."""
import json, math, sys
split = sys.argv[1] if len(sys.argv) > 1 else 'heldout'
rows = json.load(open(f'/home/claude/codi_real/a11_{split}_rows.json'))
def wilson(k, n, z=1.96):
    if n == 0: return None
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round(100 * max(0.0, (c - h) / d), 2), round(100 * min(1.0, (c + h) / d), 2)]
def rate(k, n): return dict(k=int(k), n=int(n), pct=round(100 * k / n, 2) if n else None, ci=wilson(k, n))
R = dict(split=split, n=len(rows))
cor = [r for r in rows if r['correct']]
R['accuracy'] = rate(len(cor), len(rows))
cands = [(r['problem'], v, c) for r in cor for v in r['values'] for c in v['candidates']]
R['candidates'] = len(cands)
R['twins_per_correct_problem'] = round(sum(len(r['twins']) for r in cor) / max(1, len(cor)), 2)
def prec(xs):
    s = [c['concept'] for _, _, c in xs if c['concept'] is not None]
    return rate(sum(s), len(s))
def ident(xs):
    g = {}
    for p, v, c in xs: g.setdefault((p, v['value'], tuple(c['own_carriers'])), set()).add(tuple(c['cls']))
    return rate(sum(len(s) == 1 for s in g.values()), len(g))
for tag, rk in (('', 'tierR'), ('_a10rule', 'tierR_a10')):
    tR = [(p, v, c) for p, v, c in cands if c[rk]]; tC = [x for x in tR if x[2]['tierC']]
    R['tierR_glosses' + tag] = len(tR); R['tierC_glosses' + tag] = len(tC)
    R['problems_tierR' + tag] = rate(len({p for p, _, _ in tR}), len(cor))
    R['problems_tierC' + tag] = rate(len({p for p, _, _ in tC}), len(cor))
    R['concept_precision_tierR' + tag] = prec(tR); R['concept_precision_tierC' + tag] = prec(tC)
    R['identified' + tag] = ident(tR)
tR = [(p, v, c) for p, v, c in cands if c['tierR']]; tC = [x for x in tR if x[2]['tierC']]
dt = [c['decoy'] for _, _, c in tR if c['decoy']['testable']]
R['decoys_rejected'] = rate(sum(not d['tierR'] for d in dt), len(dt)); R['decoys_untestable'] = len(tR) - len(dt)
R['coverage_rejections'] = sum(c['tierR_a10'] and not c['covered'] for _, _, c in cands)
repp = [r for r in cor if r['repeated']]
R['repeated_problems'] = rate(sum(any(c['tierR'] and c['uses_repeated'] for v in r['values'] for c in v['candidates']) for r in repp), len(repp))
R['tierR_examples'] = [dict(problem=p, value=v['value'], expr=c['expr'], own=c['own_carriers'], tierC=c['tierC'], concept=c['concept'])
                       for p, v, c in tR]
P = []
def pred(pid, text, ok, obs): P.append(dict(id=pid, text=text, verdict='confirmed' if ok else 'falsified', observed=obs))
def ge(x, t): return x['n'] > 0 and x['pct'] >= t
pred('L1', '≥ 95% of Tier R gloss units are identified', ge(R['identified'], 95), R['identified'])
pred('L2', 'Concept precision of scorable Tier C glosses ≥ 95%', ge(R['concept_precision_tierC'], 95), R['concept_precision_tierC'])
pred('L3', 'Concept precision of scorable Tier R glosses ≥ 90%', ge(R['concept_precision_tierR'], 90), R['concept_precision_tierR'])
pred('L4', 'Tier C glosses on ≥ 40% of correctly answered problems', ge(R['problems_tierC'], 40), R['problems_tierC'])
pred('L5', 'Testable constant decoys fail Tier R in ≥ 97% of cases', ge(R['decoys_rejected'], 97), R['decoys_rejected'])
pred('L6', '≥ 20% of correct problems with a repeated number have a Tier R gloss using one', ge(R['repeated_problems'], 20), R['repeated_problems'])
R['predictions'] = P
json.dump(R, open(f'/home/claude/codi_real/a11_{split}_results.json', 'w'), indent=1)
for k, v in R.items():
    if k not in ('predictions', 'tierR_examples'): print(k, v)
for p in P: print(p['id'], p['verdict'])
