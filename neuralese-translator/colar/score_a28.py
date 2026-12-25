"""Apply Amendment 28's predictions CL1–CL7 (thresholds verbatim from PREREG_AMENDMENT_28.md) to analyze_a28.py's output.
Written after the freeze and before any held-out output existed; hashed in MANIFEST_A28_score.sha256 (see RUNLOG_A28.md)."""
import sys, json
split = sys.argv[1] if len(sys.argv) > 1 else 'heldout'
R = json.load(open(f'/home/claude/colar/a28_{split}_results.json')); P = []
def pred(pid, text, ok, obs): P.append(dict(id=pid, text=text, verdict='confirmed' if ok else 'falsified', observed=obs))
def ge(x, t): return x['n'] > 0 and x['pct'] >= t
pred('CL1', '≥ 95% of Tier R gloss units identified', ge(R['identified'], 95), R['identified'])
pred('CL2', 'Testable constant decoys fail Tier R in ≥ 97%', ge(R['decoys_rejected'], 97), R['decoys_rejected'])
pred('CL3', 'Tier C glosses on ≥ 25% of correctly answered problems', ge(R['problems_tierC'], 25), R['problems_tierC'])
pred('CL4', 'Concept precision of scorable Tier C glosses ≥ 70%', ge(R['concept_precision_tierC'], 70), R['concept_precision_tierC'])
pred('CL5', "Coconut's monitor works on CoLaR: within-stratum AUROC of c2 ≥ 0.55", R['strat_c2'] is not None and R['strat_c2'] >= 0.55, R['strat_c2'])
pred('CL6', 'Within-stratum AUROC c2 > v2', R['strat_c2'] > R['strat_v2'], [R['strat_c2'], R['strat_v2']])
pred('CL7', 'The lens reads ≥ 35% of reference steps', ge(R['reference_steps_read'], 35), R['reference_steps_read'])
R['predictions'] = P
json.dump(R, open(f'/home/claude/colar/a28_{split}_results.json', 'w'), indent=1)
for p in P: print(p['id'], p['verdict'], p['observed'])
