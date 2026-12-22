# Amendment 25 — GSM-Plus: fresh perturbations, selective answering, unanswerable questions

Written 2026-12-22 UTC after Amendment 24, before any model has been run on a held-out item of `splits_a25.json`.

## Question
GSM8k and SVAMP are exhausted for Coconut and CODI-GPT2. GSM-Plus (qintongli/GSM-Plus, CC BY-SA 4.0) rewrites each GSM8k test
problem in eight ways; seven had never been given to either model. This round uses three of them, each a new text:
**numerical substitution** (new numbers, new answer), **problem understanding** (a paraphrase, same answer) and **critical thinking**
(a needed number is removed, so there is no answer). It asks: (1) does each model's monitor replicate on fresh text; (2) can the
monitor be used to answer selectively, beyond a difficulty baseline; (3) does Coconut's monitor fail on CODI and CODI's on Coconut,
as A24's exploration suggested; (4) does either monitor flag questions that cannot be answered.

## System (frozen)
`coconut/latent_runner.py` (byte-identical to A21–A24) with the Coconut adapter and the tested CODI-GPT2 adapter; `translate()` without
a gate; the GSM-Plus frame (`gsmplus_all.py`) passed as the data loader, no module replaced. Critical-thinking items carry the gold
`#### nan`, which no answer equals, so every answer to them is scored wrong. Monitors: Coconut's **c2** (A22); CODI's **v2** (A15:
Tier C units − refuted values). Selective answering: answer iff the model's own monitor ≥ 1 (Coconut c2 ≥ 1; CODI v2 ≥ 1).
Difficulty baseline at matched coverage: answer the same number of items with the fewest question numbers (`n_occ`), ties broken by
`random.Random(20270107)`. Strata: the question's number count (`occ_bin`, gold-free; GSM-Plus solutions are often not in GSM8k step
format). Statistics: `monitor_stats_v2.py`, `analyze_a25.py`.

## Data
Split by GSM8k seed (`random.Random(20270107)`): 60 development seeds and 200 held-out seeds; each seed contributes one item of each
type (180 development, 600 held-out items per model). Every model has seen the GSM8k originals of these seeds; none has seen these texts.
CODI-Llama is not run (compute); declared.

## Development (180 items per model; `a25_exploratory.json`, `a25_dev_results.json`)
Coconut: within-stratum AUROC c2 0.7126, v2 0.6022, difficulty 0.5296; answered (c2 ≥ 1) 27/66 vs abstained 12/54 (p = 0.023);
baseline 21/66. CODI-GPT2: c2 0.5936, v2 0.5862; answered (v2 ≥ 1) 12/24 vs 31/96 (p = 0.085). Answerable vs critical-thinking AUROC of
the own monitor 0.5008 (Coconut), 0.4963 (CODI). Also tried (listed in `explore_a25.py`): c1, u, ans_in, thresholds c2 ≥ 2, v2 ≥ 0.
On development data I2 and I4 miss their thresholds; the thresholds were set from the planned held-out size, not tuned.

## Predictions (held-out; answerable = numerical substitution + problem understanding)
- **I1** Coconut: within-stratum AUROC of c2 ≥ 0.60.
- **I2** Coconut: accuracy when c2 ≥ 1 exceeds accuracy when abstaining, one-sided Fisher p < 0.01.
- **I3** Coconut: selective accuracy exceeds the fewest-numbers baseline at matched coverage (bootstrap CI reported).
- **I4** CODI-GPT2: accuracy when v2 ≥ 1 exceeds accuracy when abstaining, one-sided Fisher p < 0.05.
- **I5** Coconut: its own monitor beats CODI's: within-stratum AUROC c2 − v2 ≥ 0.05.
- **I6** CODI-GPT2: Coconut's monitor does not beat CODI's: within-stratum AUROC c2 ≤ v2 + 0.02.
- **I7** Unanswerable questions are not flagged: AUROC of the own monitor, answerable items against critical-thinking items, lies in
  [0.40, 0.60] for both models.
- **I8** Pooled over both models: ≥ 95% of Tier R gloss units identified (correctly answered items).
- **I9** Pooled: testable constant decoys fail Tier R in ≥ 97%.

## Threats (declared)
- Paraphrases keep the seed's answer, and the models have seen the seeds; numerical substitution changes the answer.
- Number words and new numbers change how many question numbers the translator can read.
- I3 compares two selections of the same items; its bootstrap CI is secondary, the prediction is the direction.
- Same author; GPT-2-scale models only.
