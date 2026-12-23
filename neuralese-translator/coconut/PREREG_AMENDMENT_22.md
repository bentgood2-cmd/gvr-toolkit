# Amendment 22 — a monitor for Coconut: positive evidence beyond difficulty

Written 2026-12-22 UTC after Amendment 21's confirmatory run (Z1–Z7 final), BEFORE the held-out set below has been run.
A21's held-out rows are now development data.

## Why
On Coconut, A15's monitor (verified units − refuted values) did not transfer: refuted values occurred on 94% of problems, right or
wrong. A21 also showed that Coconut's thoughts often hold numbers copied from the question.

## Disclosed before this pre-registration (A21's 400 rows, dev)
AUROC for correctness: verified units 0.585; verified non-copy 0.583; −refuted 0.557; −refuted non-copy 0.589; v2 0.581; v2 non-copy
0.603; **values with a Tier R gloss 0.621; non-copy values with a Tier R gloss 0.626**; fraction of values explained 0.620; non-copy
0.626; −distinct non-copy readings 0.508; −copies 0.455; last thought not a copy 0.494; −occurrence count (difficulty) 0.633.
Lens features after recomputing answers: answer equals a thought reading 0.626 (accuracy 61/106 vs 82/294); answer equals the last
reading 0.627; answer equals a verified value 0.501; answer equals a Tier R value 0.549. None beats the difficulty proxy overall.
Within difficulty strata: non-copy Tier R values present, MH OR 2.96 (1.88–4.66) by reference steps, 2.75 (1.77–4.28) by
occurrences; within-stratum AUROC 0.631 / 0.628. Answer-in-thoughts: OR 2.64 / 2.94, within-stratum AUROC 0.581 / 0.615.
Sum of the two: within-stratum AUROC 0.663 / 0.677.

## Monitor (gold-free)
- **c1** = number of thought values that are not a question number and have at least one Tier R gloss (translator only).
- **c2** = c1 + [the decoded answer equals some thought's lens reading] (adds one lens feature).
A "copy" is a value equal to a number in the question. The decoded answer is recomputed in the analysis with the frozen adapter
(deterministic); `latent_runner.py` is unchanged from A21.

## System (frozen)
Coconut adapter and `translate()` (no gate) from `latent_runner.py` (A21); `monitor_stats_v2.py` (A20).

## Data
400 GSM8k test problems from the 619 in 300–1318 not used in A21, `random.Random(20270105)` (`splits_a22.json`); never run
through Coconut. Run once.

## Predictions (held-out, Coconut)
- **T1** Within-stratum AUROC of c1 (strata = reference step count, weighted by pairs) ≥ 0.58.
- **T2** MH odds ratio of a correct answer for c1 > 0, stratified by reference steps, has 95% CI lower bound > 1.
- **T3** The same stratified by the question's number count (gold-free) has 95% CI lower bound > 1.
- **T4** Within-stratum AUROC of c2 (reference steps) ≥ 0.60.
- **T5** Replication of Z1: ≥ 95% of Tier R gloss units identified (correctly answered problems).
- **T6** Replication of Z2: testable constant decoys fail Tier R in ≥ 97% of cases.
- **T7** Replication of A21's null: the MH odds ratio for "refuted value present" (by reference steps) has a 95% CI that contains 1.

## Threats (declared)
- c1 and c2 were chosen on A21's data from the features listed above.
- Reference step count is a proxy for difficulty.
- c1 does not rank errors better than the difficulty proxy overall; the claim tested is information beyond difficulty.
- Same author; one model.
