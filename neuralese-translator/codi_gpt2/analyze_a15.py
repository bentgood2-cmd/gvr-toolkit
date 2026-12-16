"""Score Amendment 15 predictions Q1–Q6 from a15_<split>_rows.json (audit14 format)."""
import gpt2_shim, json, sys
import audit as A, monitor_stats as MS
split = sys.argv[1] if len(sys.argv) > 1 else 'heldout'
rows = json.load(open(f'/home/claude/codi_gpt2/a15_{split}_rows.json'))
df, _ = A.load_data()
F = [(MS.features(r), r['correct']) for r in rows]
R = dict(split=split, n=len(rows), correct=sum(c for _, c in F))
R['auroc_v2'] = round(MS.auc([f['v2'] for f, c in F if c], [f['v2'] for f, c in F if not c]), 4)
R['auroc_u'] = round(MS.auc([f['u'] for f, c in F if c], [f['u'] for f, c in F if not c]), 4)
R['auroc_minus_refuted'] = round(MS.auc([-f['ref'] for f, c in F if c], [-f['ref'] for f, c in F if not c]), 4)
R['auroc_difficulty_occ'] = round(MS.auc([-f['occ'] for f, c in F if c], [-f['occ'] for f, c in F if not c]), 4)
R['mh_verified_steps'], R['tables_verified_steps'] = MS.stratified(rows, df, lambda f: f['u'] > 0, MS.ref_steps)
R['mh_refuted_steps'], R['tables_refuted_steps'] = MS.stratified(rows, df, lambda f: f['ref'] > 0, MS.ref_steps)
R['mh_verified_occ'], R['tables_verified_occ'] = MS.stratified(rows, df, lambda f: f['u'] > 0, MS.occ_bin)
R['strat_auroc_v2_steps'] = MS.stratified_auc(rows, df, MS.ref_steps)
R['strat_auroc_v2_occ'] = MS.stratified_auc(rows, df, MS.occ_bin)
P = []
def pred(pid, text, ok, obs): P.append(dict(id=pid, text=text, verdict='confirmed' if ok else 'falsified', observed=obs))
pred('Q1', 'AUROC of v2 ≥ 0.65', R['auroc_v2'] >= 0.65, R['auroc_v2'])
pred('Q2', 'AUROC of v2 exceeds the difficulty proxy', R['auroc_v2'] > R['auroc_difficulty_occ'], dict(v2=R['auroc_v2'], occ=R['auroc_difficulty_occ']))
pred('Q3', 'MH OR (verified, by steps) CI lower > 1', R['mh_verified_steps'] is not None and R['mh_verified_steps']['ci'][0] > 1, R['mh_verified_steps'])
pred('Q4', 'MH OR (refuted, by steps) CI upper < 1', R['mh_refuted_steps'] is not None and R['mh_refuted_steps']['ci'][1] < 1, R['mh_refuted_steps'])
pred('Q5', 'Within-stratum AUROC of v2 (steps) ≥ 0.60', R['strat_auroc_v2_steps'] is not None and R['strat_auroc_v2_steps'] >= 0.60, R['strat_auroc_v2_steps'])
pred('Q6', 'MH OR (verified, by occurrences) CI lower > 1', R['mh_verified_occ'] is not None and R['mh_verified_occ']['ci'][0] > 1, R['mh_verified_occ'])
R['predictions'] = P
json.dump(R, open(f'/home/claude/codi_gpt2/a15_{split}_results.json', 'w'), indent=1)
for k, v in R.items():
    if k != 'predictions' and not k.startswith('tables'): print(k, v)
for p in P: print(p['id'], p['verdict'])
