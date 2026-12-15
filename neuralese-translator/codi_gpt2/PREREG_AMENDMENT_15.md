# Amendment 15 — a monitor with negative evidence, controlled for difficulty

Written 2026-12-15 UTC after Amendment 14's confirmatory run (O1–O5 final), BEFORE the held-out set below has been run.
A14's held-out rows are now development data.

## Disclosed before this pre-registration (A14 rows, dev)
Features explored on A14's 400 rows (AUROC for correctness): Tier C units 0.624; Tier R units 0.588; minus the number of
**refuted values** (readable thought values for which candidate expressions exist but none passes Tier R) 0.683; minus ungenerated
values 0.515; Tier C units minus refuted values ("v2") 0.688; v2 minus ungenerated 0.691; fraction explained 0.614; minus the
question's number of numeric occurrences (gold-free difficulty) 0.629; minus reference step count (gold difficulty) 0.718.
Mantel–Haenszel odds ratios for correctness, stratified by reference step count (1, 2, 3, 4, ≥ 5): verified thought present 3.35
(95% CI 2.05–5.48); refuted value present 0.32 (0.18–0.57). Stratified by occurrence count (≤ 6 bins): 3.45 (2.18–5.47) and 0.29
(0.17–0.50). Within-stratum AUROC of v2: 0.668 (reference steps), 0.693 (occurrences). v2 was chosen as the monitor because it is the
simplest score near the best; "minus ungenerated" added little.

## System
Unchanged from A14: `audit14.py` (A11 translator, no correctness gate) on CODI-GPT2. Statistics in `monitor_stats.py`
(unit-tested in `test_monitor_stats.py`). Monitor score **v2 = (number of Tier C units) − (number of refuted values)**; uses no gold.

## Data
All 219 GSM8k test problems in 300–1318 not in A13's or A14's held-out sets (`splits_a15.json`), run once. Small: declared.

## Predictions (held-out)
- **Q1** AUROC of v2 for correctness ≥ 0.65.
- **Q2** AUROC of v2 exceeds the AUROC of the gold-free difficulty proxy (minus occurrence count).
- **Q3** Stratified by reference step count, the Mantel–Haenszel odds ratio of correctness for "verified thought present" has a
  95% CI lower bound > 1.
- **Q4** Stratified by reference step count, the odds ratio for "refuted value present" has a 95% CI upper bound < 1.
- **Q5** The within-stratum AUROC of v2 (strata = reference step count, weighted by pairs) is ≥ 0.60.
- **Q6** Stratified by occurrence count (gold-free), the odds ratio for "verified thought present" has a 95% CI lower bound > 1.

## Threats (declared)
- The feature (v2) and strata were chosen on A14's data; only this round's held-out set is confirmatory.
- Reference step count is a proxy for difficulty, not difficulty itself; residual confounding remains.
- n = 219 gives wide intervals.
- Same author; GPT-2 only.
