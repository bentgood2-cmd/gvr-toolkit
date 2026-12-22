# Amendment 24 — Coconut: the monitor on both datasets, and answer repair from verified thoughts

Written 2026-12-22 UTC after Amendment 23 (R1–R7 final), before Coconut has been run on any problem in `splits_a24.json`.

## Development evidence (all on rows already seen; `a24_exploratory*.json`)
Coconut, GSM8k dev = A21 dev (20) + A21 + A22 held-out (820); SVAMP dev = A23 dev + held-out (700).
- Combined monitors: within-stratum AUROC (reference steps) of c2 / c2 − [refuted present] / c2 − #refuted / c2 − #unit mismatches /
  c2 − refuted − mismatches / c1 − refuted / −refuted / −#refuted: GSM8k 0.6824 / 0.6775 / 0.6425 / 0.6828 / 0.678 / 0.6487 / 0.5104 /
  0.5728; SVAMP 0.7923 / 0.7889 / 0.8034 / 0.7957 / 0.7925 / 0.6165 / 0.6238 / 0.7365. No combination is better than c2 by more than
  0.011 on either dataset and better on both; none is adopted.
- A19's WordNet unit check (v4) flags verified units on 5/458 wrong and 2/242 right SVAMP problems (3/542, 2/278 GSM8k). Not pursued.
- Coconut's c1/c2 on CODI-GPT2's seen rows (A14+A15 GSM8k; A16 SVAMP): within-stratum AUROC c1 0.6315 / 0.417, c2 0.625 / 0.4782,
  against CODI's v2 0.685 / 0.6013. Coconut's monitor does not transfer to CODI on dev. No fresh CODI-GPT2 data remain; exploratory only.
- Repair: replace the decoded answer by a verified thought value when the answer is not among the thoughts' lens readings. Six rules
  (`explore_repair.py`) and a gate on the question's number count k ∈ {2,…,6, ∞} (`explore_repair_gate.py`). Best rule **Rf** (largest
  c1 value): net (wrong→right − right→wrong) +14 on SVAMP (18 − 4) and −76 on GSM8k (1 − 77); no gate makes GSM8k non-negative.
  Gold among the thought readings on wrong answers: 44/542 GSM8k (8.1%), 74/458 SVAMP (16.2%).

## System (frozen)
Coconut adapter and `translate()` (no gate) from `coconut/latent_runner.py` (byte-identical to A21–A23). GSM8k via the default loader;
SVAMP passed as the data loader (`svamp_data.frame`). c1, c2 as A22. Repair rule Rf: if the decoded answer equals no lens reading of the
thoughts and some c1 value exists, answer with the largest c1 value. Statistics: `monitor_stats_v2.py`.

## Data
All remaining fresh problems: the 219 GSM8k test problems (300–1318) not in A21/A22, and the 300 non-dev SVAMP problems not in A23
(`splits_a24.json`, no sampling). Each translated once.

## Predictions
- **X1** GSM8k: within-stratum AUROC of c2 (reference steps) ≥ 0.60.
- **X2** SVAMP: within-stratum AUROC of c2 (reference steps) ≥ 0.65.
- **X3** Refuted values add nothing to c2: within-stratum AUROC of c2 − [refuted present] ≤ that of c2 + 0.02, on each dataset.
- **X4** SVAMP: repair rule Rf fixes more answers than it breaks (wrong→right > right→wrong).
- **X5** GSM8k: repair rule Rf breaks more answers than it fixes (right→wrong > wrong→right).
- **X6** On each dataset, the gold answer is among the thoughts' lens readings on ≤ 25% of wrong answers.
- **X7** Pooled: ≥ 95% of Tier R gloss units identified (correctly answered problems).
- **X8** Pooled: testable constant decoys fail Tier R in ≥ 97% of cases.

Secondary (reported, not predictions): one-sided sign tests for X4 and X5 on the changed answers whose correctness changed;
accuracy before and after repair; overall AUROCs; the difficulty proxy.

## Threats (declared)
- X4 rests on few changed answers (about 6 per 100 SVAMP problems on dev), so it has low power; its sign test is reported.
- Rule Rf was chosen among those tried on development data; the held-out sets decide.
- Same author; one model; these are the last fresh problems for Coconut on both datasets.
