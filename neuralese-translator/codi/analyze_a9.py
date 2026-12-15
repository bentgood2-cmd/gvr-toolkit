"""Score Amendment 9 predictions J1–J6 from a9_<split>_rows.json, with Wilson 95% intervals. Writes a9_<split>_results.json."""
import json, math, sys
split = sys.argv[1] if len(sys.argv) > 1 else 'heldout'
rows = json.load(open(f'/home/claude/codi_real/a9_{split}_rows.json'))
def wilson(k, n, z=1.96):
    if n == 0: return None
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round(100 * max(0.0, (c - h) / d), 2), round(100 * min(1.0, (c + h) / d), 2)]
def rate(k, n): return dict(k=int(k), n=int(n), pct=round(100 * k / n, 2) if n else None, ci=wilson(k, n))
R = dict(split=split, n=len(rows))
cor = [r for r in rows if r['correct']]
R['accuracy'] = rate(len(cor), len(rows))
cands = [(r['problem'], c) for r in cor for v in r['values'] for c in v['candidates']]
acc = [c for _, c in cands if c['accepted']]
R['problems_with_candidate'] = rate(sum(any(v['candidates'] for v in r['values']) for r in cor), len(cor))
R['problems_with_accepted'] = rate(sum(any(c['accepted'] for v in r['values'] for c in v['candidates']) for r in cor), len(cor))
R['candidates'] = len(cands); R['accepted'] = len(acc)
R['candidates_with_twin'] = sum(len(c['twins']) > 0 for _, c in cands)
t1 = [c for _, c in cands if c['twins']]
tr = [c for c in t1 if c['twins'][0]['tracking']]
R['tracking_first_twin'] = rate(len(tr), len(t1))
R['mediation_given_tracking'] = rate(sum(c['twins'][0]['mediation'] for c in tr), len(tr))
vs = [c['score']['value'] for c in acc if c['score']['value'] is not None]
cs = [c['score']['concept'] for c in acc if c['score']['concept'] is not None]
R['value_precision'] = rate(sum(vs), len(vs)); R['concept_precision'] = rate(sum(cs), len(cs))
R['unscorable_value'] = sum(c['score']['value'] is None for c in acc)
dec = [c['decoy'] for c in acc if 'decoy' in c]
R['decoys_rejected'] = rate(sum(not d['accepted'] for d in dec), len(dec))
R['decoys_untestable'] = sum(not d['tested'] for d in dec); R['accepted_without_decoy'] = sum('decoy' not in c for c in acc)
R['accepted_examples'] = [dict(problem=p, expr=c['expr'], value=c['value'], carriers=c['carriers'], score=c['score']) for p, c in cands if c['accepted']][:40]
P = []
def pred(pid, text, ok, obs): P.append(dict(id=pid, text=text, verdict='confirmed' if ok else 'falsified', observed=obs))
pred('J1', 'The generator proposes a candidate on ≥ 60% of problems', R['problems_with_candidate']['pct'] >= 60, R['problems_with_candidate'])
pred('J2', 'At least one gloss is accepted on ≥ 30% of problems', R['problems_with_accepted']['pct'] >= 30, R['problems_with_accepted'])
pred('J3', 'Value precision of accepted glosses ≥ 90%', R['value_precision']['n'] > 0 and R['value_precision']['pct'] >= 90, R['value_precision'])
pred('J4', 'Concept precision of scorable accepted glosses ≥ 85%', R['concept_precision']['n'] > 0 and R['concept_precision']['pct'] >= 85, R['concept_precision'])
pred('J5', 'Decoys rejected in ≥ 95% of cases', R['decoys_rejected']['n'] > 0 and R['decoys_rejected']['pct'] >= 95, R['decoys_rejected'])
pred('J6', 'Mediation given first-twin tracking ≥ 60%', R['mediation_given_tracking']['pct'] >= 60, R['mediation_given_tracking'])
R['predictions'] = P
json.dump(R, open(f'/home/claude/codi_real/a9_{split}_results.json', 'w'), indent=1)
for k, v in R.items():
    if k not in ('predictions', 'accepted_examples'): print(k, v)
for p in P: print(p['id'], p['verdict'])
