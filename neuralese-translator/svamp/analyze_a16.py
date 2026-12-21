"""Score Amendment 16 predictions S1–S8. usage: python3 analyze_a16.py heldout|dev"""
import sys, json, math
split = sys.argv[1] if len(sys.argv) > 1 else 'heldout'
sys.path.insert(0, '/home/claude/svamp_round'); sys.path.insert(0, '/home/claude/codi_gpt2'); sys.path.insert(1, '/home/claude/codi_real')
import svamp_shim, audit as A, monitor_stats as MS, distractor as DS
HERE = '/home/claude/svamp_round'
df, _ = A.load_data()
def wilson(k, n, z=1.96):
    if n == 0: return None
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round(100 * max(0.0, (c - h) / d), 2), round(100 * min(1.0, (c + h) / d), 2)]
def rate(k, n): return dict(k=int(k), n=int(n), pct=round(100 * k / n, 2) if n else None, ci=wilson(k, n))
R = {}
for model in ('gpt2', 'llama'):
    rows = json.load(open(f'{HERE}/a16_{model}_{split}_rows.json'))
    F = [(MS.features(r), r['correct']) for r in rows]
    X = dict(n=len(rows), accuracy=rate(sum(c for _, c in F), len(F)))
    X['auroc_v2'] = round(MS.auc([f['v2'] for f, c in F if c], [f['v2'] for f, c in F if not c]), 4)
    X['auroc_u'] = round(MS.auc([f['u'] for f, c in F if c], [f['u'] for f, c in F if not c]), 4)
    X['auroc_minus_refuted'] = round(MS.auc([-f['ref'] for f, c in F if c], [-f['ref'] for f, c in F if not c]), 4)
    X['auroc_difficulty_occ'] = round(MS.auc([-f['occ'] for f, c in F if c], [-f['occ'] for f, c in F if not c]), 4)
    X['acc_with_unit'] = rate(sum(c for f, c in F if f['u'] > 0), sum(f['u'] > 0 for f, _ in F))
    X['acc_without_unit'] = rate(sum(c for f, c in F if f['u'] == 0), sum(f['u'] == 0 for f, _ in F))
    X['mh_verified_steps'] = MS.stratified(rows, df, lambda f: f['u'] > 0, MS.ref_steps)[0]
    X['mh_refuted_steps'] = MS.stratified(rows, df, lambda f: f['ref'] > 0, MS.ref_steps)[0]
    ds = DS.distractor_rows(rows); u = {}
    for x in ds: u.setdefault((x['problem'], x['value'], x['correct']), []).append(x['distractor'])
    X['distractor_units_all'] = rate(sum(any(v) for v in u.values()), len(u))
    X['distractor_units_wrong'] = rate(sum(any(v) for k, v in u.items() if not k[2]), sum(not k[2] for k in u))
    X['distractor_units_right'] = rate(sum(any(v) for k, v in u.items() if k[2]), sum(k[2] for k in u))
    X['distractor_examples'] = [dict(problem=k[0], value=k[1], correct=k[2]) for k, v in u.items() if any(v)][:12]
    R[model] = X
g, l = R['gpt2'], R['llama']
P = []
def pred(pid, text, ok, obs): P.append(dict(id=pid, text=text, verdict='confirmed' if ok else 'falsified', observed=obs))
pred('S1', 'GPT-2: AUROC of v2 ≥ 0.60', g['auroc_v2'] >= 0.60, g['auroc_v2'])
pred('S2', 'GPT-2: MH OR (refuted, by steps) CI upper < 1', g['mh_refuted_steps'] is not None and g['mh_refuted_steps']['ci'][1] < 1, g['mh_refuted_steps'])
pred('S3', 'GPT-2: MH OR (verified, by steps) < 2', g['mh_verified_steps'] is not None and g['mh_verified_steps']['OR'] < 2, g['mh_verified_steps'])
pred('S4', 'GPT-2: difficulty proxy AUROC exceeds v2', g['auroc_difficulty_occ'] > g['auroc_v2'], dict(occ=g['auroc_difficulty_occ'], v2=g['auroc_v2']))
pred('S5', 'GPT-2: ≥ 30% of verified units use a distractor', (g['distractor_units_all']['pct'] or 0) >= 30, g['distractor_units_all'])
pred('S6', 'GPT-2: distractor share higher on wrong than right answers', (g['distractor_units_wrong']['pct'] or 0) > (g['distractor_units_right']['pct'] or 0),
     dict(wrong=g['distractor_units_wrong'], right=g['distractor_units_right']))
pred('S7', 'Llama: AUROC of v2 ≥ 0.55', l['auroc_v2'] >= 0.55, l['auroc_v2'])
pred('S8', 'Llama: ≥ 20% of verified units use a distractor', (l['distractor_units_all']['pct'] or 0) >= 20, l['distractor_units_all'])
R['predictions'] = P
json.dump(R, open(f'{HERE}/a16_{split}_results.json', 'w'), indent=1)
for m in ('gpt2', 'llama'):
    print('==', m)
    for k, v in R[m].items():
        if k != 'distractor_examples': print(' ', k, v)
for p in P: print(p['id'], p['verdict'])
