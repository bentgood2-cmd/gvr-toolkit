# Amendment 23 — Coconut's monitor out of distribution (SVAMP)

Written 2026-12-22 UTC after Amendment 22's confirmatory run (T1–T7 final), BEFORE Coconut has been run on any SVAMP problem
(development included).

## Question
A22 built a monitor for Coconut from positive evidence on GSM8k. Does it hold on SVAMP, a dataset of a different style with
deliberate distractor numbers, which Coconut was not trained on? And does Coconut, like both CODI models in A16, compute with
distractors when it answers wrongly?

## System (frozen)
Coconut adapter and `translate()` (no gate) from `coconut/latent_runner.py` (byte-identical to A21/A22), with SVAMP passed as the
data loader (`svamp/svamp_data.py`; no shim). Monitor c1, c2 exactly as A22 (`coconut/analyze_a22.py` definitions). Distractor =
a question number that the reference equation never uses (`svamp/distractor.ref_literals`, scoring only). Statistics:
`monitor_stats_v2.py`.

## Data
Held-out: 600 SVAMP problems from A16's 900 non-dev problems, `random.Random(20270106)` (`splits_a23.json`), run once. Dev: A16's
dev 100, used only to check that the pipeline runs (timing and errors); its monitor statistics are not computed before the held-out run.

## Predictions (held-out, Coconut, SVAMP)
- **R1** Within-stratum AUROC of c1 (strata = reference step count) ≥ 0.55.
- **R2** MH odds ratio of a correct answer for c1 > 0 (by reference steps) has 95% CI lower bound > 1.
- **R3** Overall AUROC of c2 ≥ 0.60.
- **R4** ≥ 95% of Tier R gloss units identified (correctly answered problems).
- **R5** Testable constant decoys fail Tier R in ≥ 97% of cases.
- **R6** Verified (Tier C) units on wrong answers use a distractor more often than on right answers: one-sided Fisher p < 0.01
  (A16's finding, on a third model).
- **R7** Model-specificity: the MH odds ratio for "refuted value present" (by reference steps) has a 95% CI containing 1, as on
  Coconut-GSM8k (A21, A22), although refuted values were strongly predictive for both CODI models on SVAMP.

## Threats (declared)
- SVAMP references are mostly one or two steps, so reference-step strata are coarse.
- SVAMP was built from simpler datasets; Coconut's accuracy and translation coverage may differ from GSM8k.
- Same author; one model.
