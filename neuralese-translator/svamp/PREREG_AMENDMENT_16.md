# Amendment 16 — the frozen monitor out of distribution: SVAMP, on both released models

Written 2026-12-15 UTC after Amendment 15's confirmatory run (Q1–Q6 final), BEFORE the held-out sets below have been run.

## Data
SVAMP (ChilleD/SVAMP, train.json + test.json, 1,000 problems; sha256 in `MANIFEST_A16_pre.sha256`), an arithmetic word-problem set
with deliberate distractor numbers, not used in CODI's training. `svamp_data.py` writes each reference Equation as post-order steps
in GSM8k format (998/1,000 programs verify; `test_svamp_data.py`). Splits (`splits_a16.json`): dev = 100 problems
(`random.Random(20261229)`), held-out CODI-GPT2 = the other 900, held-out CODI-Llama = 120 of those 900 (`random.Random(20261230)`).

## System (frozen)
`audit16.py` = audit11's loop verbatim without the correctness gate (`test_a16.py`: identical to audit14 row for row), monitor v2 and
Mantel–Haenszel statistics from `codi_gpt2/monitor_stats.py`, both models as in A13 (GPT-2) and A7–A12 (Llama).

## Disclosed before this pre-registration (SVAMP dev, 100 problems on GPT-2, 10 on Llama)
GPT-2 dev: accuracy 37/100; AUROC of v2 0.651; with a verified thought 7/20 correct, without 30/80; MH OR (by reference steps)
verified 0.96 (0.35–2.63), refuted 0.30 (0.13–0.71); AUROC of minus occurrence count 0.805. The A12 route judge is not used on SVAMP: on
one-step references it accepted 22/24 verified thoughts on wrong answers, including plain distractor sums (e.g. emails + letters when
only emails are asked about), because subtracting a two-number term cancels the distractor. Instead, a scoring-only criterion:
a gloss is a **distractor gloss** if one of its question-number operands is not a literal of the reference program (`distractor.py`).
Dev: on wrong answers 8/16 verified units use a distractor, on right answers 3/8.

## Predictions (held-out)
- **S1** GPT-2: AUROC of v2 ≥ 0.60.
- **S2** GPT-2: MH OR for "refuted value present", stratified by reference steps, has 95% CI upper bound < 1.
- **S3** GPT-2: MH OR for "verified thought present", stratified by reference steps, is < 2 (point estimate; on GSM8k it was 4.83).
- **S4** GPT-2: the gold-free difficulty proxy (minus occurrence count) has a higher AUROC than v2.
- **S5** GPT-2: ≥ 30% of verified gloss units (Tier C, all problems) use a distractor number.
- **S6** GPT-2: the share of verified units using a distractor is higher on wrong answers than on right answers (point estimate).
- **S7** Llama: AUROC of v2 ≥ 0.55.
- **S8** Llama: ≥ 20% of verified gloss units use a distractor number.

## Threats (declared)
- SVAMP references are single equations; "distractor" is defined by the reference's literals, and a number equal to a reference
  literal by coincidence is not counted as a distractor.
- The held-out sets overlap (Llama's 120 ⊂ GPT-2's 900), so the two models are compared on shared problems.
- Llama n = 120 is small.
- Same author; dev statistics informed S3–S6.
