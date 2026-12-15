"""Score Amendment 10 predictions K1–K7 from a10_<split>_rows.json, with Wilson 95% intervals. Writes a10_<split>_results.json."""
import json, math, sys
split = sys.argv[1] if len(sys.argv) > 1 else 'heldout'
rows = json.load(open(f'/home/claude/codi_real/a10_{split}_rows.json'))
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
def tier_sets(rk):
    tR = [(p, v, c) for p, v, c in cands if c[rk]]
    return tR, [(p, v, c) for p, v, c in tR if c['tierC']]
def prec(xs):
    s = [c['concept'] for _, _, c in xs if c['concept'] is not None]
    return rate(sum(s), len(s))
def ident(xs, key):
    g = {}
    for p, v, c in xs: g.setdefault(key(p, v, c), set()).add(tuple(c['cls']))
    return rate(sum(len(s) == 1 for s in g.values()), len(g))
for tag, rk, dk, ak in (('', 'tierR', 'tierR', 'all_change_tracked'), ('_orig', 'tierR_orig', 'tierR_orig', 'all_change_tracked_orig')):
    tR, tC = tier_sets(rk)
    R['tierR_glosses' + tag] = len(tR); R['tierC_glosses' + tag] = len(tC)
    R['problems_tierR' + tag] = rate(len({p for p, _, _ in tR}), len(cor))
    R['problems_tierC' + tag] = rate(len({p for p, _, _ in tC}), len(cor))
    R['concept_precision_tierR' + tag] = prec(tR); R['concept_precision_tierC' + tag] = prec(tC)
    # primary unit (DEVNOTE_A10): a gloss names its own carriers, so identification is per (problem, value, own carrier set)
    if tag == '':
        R['identified'] = ident(tR, lambda p, v, c: (p, v['value'], tuple(c['own_carriers'])))
        R['identified_per_value'] = ident(tR, lambda p, v, c: (p, v['value']))
    else:
        R['identified' + tag] = ident(tR, lambda p, v, c: (p, v['value']))
    dt = [c['decoy'] for _, _, c in tR if c['decoy']['testable']]
    R['decoys_rejected' + tag] = rate(sum(not d[dk] for d in dt), len(dt)); R['decoys_untestable' + tag] = len(tR) - len(dt)
    allch = [c for _, _, c in cands if c[ak] and c['invariance']]
    R['invariance_given_change' + tag] = rate(sum(c[rk] for c in allch), len(allch))
tR, tC = tier_sets('tierR')
R['tierR_examples'] = [dict(problem=p, value=v['value'], expr=c['expr'], carriers=v['carriers'], tierC=c['tierC'], concept=c['concept'], own=c['own_carriers'],
                            n_change=len(c['change']), n_invariance=len(c['invariance'])) for p, v, c in tR]
P = []
def pred(pid, text, ok, obs): P.append(dict(id=pid, text=text, verdict='confirmed' if ok else 'falsified', observed=obs))
def ge(x, t): return x['n'] > 0 and x['pct'] >= t
pred('K1', 'Tier R glosses on ≥ 40% of correctly answered problems', ge(R['problems_tierR'], 40), R['problems_tierR'])
pred('K2', 'Concept precision of scorable Tier R glosses ≥ 80%', ge(R['concept_precision_tierR'], 80), R['concept_precision_tierR'])
pred('K3', 'Concept precision of scorable Tier C glosses ≥ 85%', ge(R['concept_precision_tierC'], 85), R['concept_precision_tierC'])
pred('K4', 'Tier C glosses on ≥ 25% of correctly answered problems', ge(R['problems_tierC'], 25), R['problems_tierC'])
pred('K5', '≥ 85% of Tier R gloss units are identified (one functional class)', ge(R['identified'], 85), R['identified'])
pred('K6', 'Constant decoys fail Tier R in ≥ 95% of testable cases', ge(R['decoys_rejected'], 95), R['decoys_rejected'])
pred('K7', 'Invariance holds for ≥ 80% of candidates that track all change twins', ge(R['invariance_given_change'], 80), R['invariance_given_change'])
R['predictions'] = P
json.dump(R, open(f'/home/claude/codi_real/a10_{split}_results.json', 'w'), indent=1)
for k, v in R.items():
    if k not in ('predictions', 'tierR_examples'): print(k, v)
for p in P: print(p['id'], p['verdict'])
