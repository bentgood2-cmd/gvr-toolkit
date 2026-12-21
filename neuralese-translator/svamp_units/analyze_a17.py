"""Score Amendment 17 predictions U1–U6 from a17_<split>_rows.json (CODI-Llama, SVAMP, audit16 format)."""
import sys, json, math, collections
split = sys.argv[1] if len(sys.argv) > 1 else 'heldout'
sys.path.insert(0, '/home/claude/a17'); sys.path.insert(0, '/home/claude/svamp_round'); sys.path.insert(0, '/home/claude/codi_gpt2'); sys.path.insert(1, '/home/claude/codi_real')
import svamp_shim, audit as A, audit9 as G, route_score as RS, monitor_stats as MS, monitor_v3 as M3, units as UN, distractor as DS
HERE = '/home/claude/a17'
rows = json.load(open(f'{HERE}/a17_{split}_rows.json')); df, _ = A.load_data()
def wilson(k, n, z=1.96):
    if n == 0: return None
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round(100 * max(0.0, (c - h) / d), 2), round(100 * min(1.0, (c + h) / d), 2)]
def rate(k, n): return dict(k=int(k), n=int(n), pct=round(100 * k / n, 2) if n else None, ci=wilson(k, n))
def fisher_greater(a, b, c, d):
    n1, n2, k = a + b, c + d, a + c
    return sum(math.comb(n1, x) * math.comb(n2, k - x) for x in range(a, min(n1, k) + 1)) / math.comb(n1 + n2, k)
R = dict(split=split, n=len(rows), accuracy=rate(sum(r['correct'] for r in rows), len(rows)))
units = {}
for r in rows:
    q = df.question[r['problem']]; U = UN.units(q); Q = UN.qwords(q); st = A.parse_program(df.answer[r['problem']])
    lits = DS.ref_literals(st) if st else []
    for v in r['values']:
        tr = None
        for c in v['candidates']:
            if not (c['tierR'] and c.get('tierC')): continue
            tr = tr or RS.trees('a11', q, v['value']); E = tr[c['expr']]
            ops = [l[1] for l in G.leaves(E) if l[0] == 'q']
            key = (r['problem'], v['value'], tuple(c['own_carriers']))
            units.setdefault(key, dict(correct=r['correct'], mm=False, dis=False, exprs=[]))
            units[key]['mm'] |= UN.mismatch(E, U, Q)[1]
            units[key]['dis'] |= any(not any(A.close(o, l) for l in lits) for o in ops)
            units[key]['exprs'].append(c['expr'])
W = [u for u in units.values() if not u['correct']]; Rt = [u for u in units.values() if u['correct']]
R['mismatch_wrong'] = rate(sum(u['mm'] for u in W), len(W)); R['mismatch_right'] = rate(sum(u['mm'] for u in Rt), len(Rt))
R['mismatch_fisher_p'] = fisher_greater(R['mismatch_wrong']['k'], len(W) - R['mismatch_wrong']['k'], R['mismatch_right']['k'], len(Rt) - R['mismatch_right']['k'])
MM = [u for u in units.values() if u['mm']]
R['mismatch_precision'] = rate(sum(u['dis'] for u in MM), len(MM))
R['distractor_wrong'] = rate(sum(u['dis'] for u in W), len(W)); R['distractor_right'] = rate(sum(u['dis'] for u in Rt), len(Rt))
R['distractor_fisher_p'] = fisher_greater(R['distractor_wrong']['k'], len(W) - R['distractor_wrong']['k'], R['distractor_right']['k'], len(Rt) - R['distractor_right']['k'])
F = [(M3.features(r, df), r['correct']) for r in rows]
au = lambda k: round(MS.auc([x[k] for x, c in F if c], [x[k] for x, c in F if not c]), 4)
R['auroc_v2'] = au('v2'); R['auroc_v3'] = au('v3')
tabs = collections.defaultdict(lambda: [0, 0, 0, 0])
for r, (x, c) in zip(rows, F): tabs[MS.ref_steps(r, df)][(0 if x['mm'] > 0 else 2) + (0 if c else 1)] += 1
R['mh_mismatch_steps'] = MS.mantel_haenszel([tuple(t) for t in tabs.values()]); R['tables_mismatch_steps'] = {str(k): v for k, v in sorted(tabs.items())}
R['problems_with_mismatch'] = sum(x['mm'] > 0 for x, _ in F)
R['mh_refuted_steps'] = MS.stratified(rows, df, lambda f: f['ref'] > 0, MS.ref_steps)[0]
R['mismatch_examples'] = [dict(problem=k[0], value=k[1], correct=u['correct'], distractor=u['dis'], exprs=u['exprs'][:3]) for k, u in units.items() if u['mm']][:20]
P = []
def pred(pid, text, ok, obs): P.append(dict(id=pid, text=text, verdict='confirmed' if ok else 'falsified', observed=obs))
pred('U1', 'Unit mismatch more often on wrong than right answers (Fisher p < 0.05)', R['mismatch_fisher_p'] < 0.05, dict(p=R['mismatch_fisher_p'], wrong=R['mismatch_wrong'], right=R['mismatch_right']))
pred('U2', '≥ 60% of mismatched units use a reference distractor', R['mismatch_precision']['n'] > 0 and R['mismatch_precision']['pct'] >= 60, R['mismatch_precision'])
pred('U3', 'AUROC of v3 exceeds AUROC of v2', R['auroc_v3'] > R['auroc_v2'], dict(v2=R['auroc_v2'], v3=R['auroc_v3']))
pred('U4', 'MH OR for a mismatched unit present < 1', R['mh_mismatch_steps'] is not None and R['mh_mismatch_steps']['OR'] < 1, R['mh_mismatch_steps'])
pred('U5', 'Distractor units more often on wrong than right answers (Fisher p < 0.01)', R['distractor_fisher_p'] < 0.01, dict(p=R['distractor_fisher_p'], wrong=R['distractor_wrong'], right=R['distractor_right']))
pred('U6', 'MH OR for refuted value present, CI upper < 1', R['mh_refuted_steps'] is not None and R['mh_refuted_steps']['ci'][1] < 1, R['mh_refuted_steps'])
R['predictions'] = P
json.dump(R, open(f'{HERE}/a17_{split}_results.json', 'w'), indent=1)
for k, v in R.items():
    if k not in ('predictions', 'mismatch_examples') and not k.startswith('tables'): print(k, v)
for p in P: print(p['id'], p['verdict'])
