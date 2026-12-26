"""Score Amendment 19 predictions W1–W6 from a19_<split>_rows.json (CODI-Llama, SVAMP) with the v4 unit check."""
import sys, json, math, collections
split = sys.argv[1] if len(sys.argv) > 1 else 'heldout'
sys.path.insert(0, '/home/claude/a19'); sys.path.insert(1, '/home/claude/a18'); sys.path.insert(0, '/home/claude/a17'); sys.path.insert(0, '/home/claude/svamp_round')
sys.path.insert(0, '/home/claude/codi_gpt2'); sys.path.insert(1, '/home/claude/codi_real')
import svamp_shim, audit as A, audit9 as G, route_score as RS, monitor_stats as MS, units_lex as UL, distractor as DS
HERE = '/home/claude/a19'
rows = json.load(open(f'{HERE}/a19_{split}_rows.json')); df, _ = A.load_data()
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
    q = df.question[r['problem']]; U = UL.units(q); Q = UL.qwords(q); N = UL.qnouns(q); st = A.parse_program(df.answer[r['problem']])
    lits = DS.ref_literals(st) if st else []
    for v in r['values']:
        tr = None
        for c in v['candidates']:
            if not (c['tierR'] and c.get('tierC')): continue
            tr = tr or RS.trees('a11', q, v['value']); E = tr[c['expr']]
            ops = [l[1] for l in G.leaves(E) if l[0] == 'q']
            k = (r['problem'], v['value'], tuple(c['own_carriers']))
            u = units.setdefault(k, dict(correct=r['correct'], mm=False, dis=False, exprs=[]))
            u['mm'] |= UL.mismatch(E, U, Q, N)[1]; u['dis'] |= any(not any(A.close(o, l) for l in lits) for o in ops); u['exprs'].append(c['expr'])
W = [u for u in units.values() if not u['correct']]; Rt = [u for u in units.values() if u['correct']]
def contrast(key):
    a, c = sum(u[key] for u in W), sum(u[key] for u in Rt)
    return rate(a, len(W)), rate(c, len(Rt)), fisher_greater(a, len(W) - a, c, len(Rt) - c)
R['mismatch_wrong'], R['mismatch_right'], R['mismatch_fisher_p'] = contrast('mm')
R['distractor_wrong'], R['distractor_right'], R['distractor_fisher_p'] = contrast('dis')
MM = [u for u in units.values() if u['mm']]; R['mismatch_precision'] = rate(sum(u['dis'] for u in MM), len(MM))
mmprob = collections.Counter(k[0] for k, u in units.items() if u['mm'])
pos, neg, pos3, neg3 = [], [], [], []
for r in rows:
    f = MS.features(r); (pos if r['correct'] else neg).append(f['v2']); (pos3 if r['correct'] else neg3).append(f['v2'] - mmprob[r['problem']])
R['auroc_v2'] = round(MS.auc(pos, neg), 4); R['auroc_v3'] = round(MS.auc(pos3, neg3), 4); R['auroc_gain'] = round(R['auroc_v3'] - R['auroc_v2'], 4)
tabs = collections.defaultdict(lambda: [0, 0, 0, 0])
for r in rows: tabs[MS.ref_steps(r, df)][(0 if mmprob[r['problem']] else 2) + (0 if r['correct'] else 1)] += 1
R['mh_mismatch_steps'] = MS.mantel_haenszel([tuple(t) for t in tabs.values()]); R['tables_mismatch_steps'] = {str(k): v for k, v in sorted(tabs.items())}
R['problems_with_mismatch'] = len(mmprob)
R['mh_refuted_steps'] = MS.stratified(rows, df, lambda f: f['ref'] > 0, MS.ref_steps)[0]
R['mismatch_examples'] = [dict(problem=k[0], value=k[1], correct=u['correct'], distractor=u['dis'], exprs=u['exprs'][:3]) for k, u in units.items() if u['mm']]
P = []
def pred(pid, text, ok, obs): P.append(dict(id=pid, text=text, verdict='confirmed' if ok else 'falsified', observed=obs))
pred('W1', 'Unit mismatch more often on wrong than right answers (Fisher p < 0.05)', R['mismatch_fisher_p'] < 0.05, dict(p=R['mismatch_fisher_p'], wrong=R['mismatch_wrong'], right=R['mismatch_right']))
pred('W2', '≥ 70% of mismatched units use a reference distractor', R['mismatch_precision']['n'] > 0 and R['mismatch_precision']['pct'] >= 70, R['mismatch_precision'])
pred('W3', 'AUROC gain of v3 over v2 ≥ 0.01', R['auroc_gain'] >= 0.01, dict(v2=R['auroc_v2'], v3=R['auroc_v3'], gain=R['auroc_gain']))
pred('W4', 'MH OR for a mismatched unit present < 0.5', R['mh_mismatch_steps'] is not None and R['mh_mismatch_steps']['OR'] < 0.5, R['mh_mismatch_steps'])
pred('W5', 'Distractor units more often on wrong than right answers (Fisher p < 0.01)', R['distractor_fisher_p'] < 0.01, dict(p=R['distractor_fisher_p'], wrong=R['distractor_wrong'], right=R['distractor_right']))
pred('W6', 'MH OR for refuted value present, CI upper < 1', R['mh_refuted_steps'] is not None and R['mh_refuted_steps']['ci'][1] < 1, R['mh_refuted_steps'])
R['predictions'] = P
json.dump(R, open(f'{HERE}/a19_{split}_results.json', 'w'), indent=1)
for k, v in R.items():
    if k not in ('predictions', 'mismatch_examples') and not k.startswith('tables'): print(k, v)
for p in P: print(p['id'], p['verdict'])
