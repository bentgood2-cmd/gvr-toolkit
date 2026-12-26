# Amendment 29 — CoLaR on SVAMP: distractors, a repaired concept measure, selective answering

Written 2026-12-25 UTC after Amendment 28, before CoLaR has been run on any problem in `splits_a29.json`'s held-out list.

## Questions
1. Do CoLaR's verified thoughts compute with numbers the question never needed when it answers wrongly, as on CODI-GPT2,
   CODI-Llama (A16) and Coconut (A23)?
2. A28's CL4 failed because CoLaR's thoughts hold operands and the concept measure counts only reference results. The repaired,
   **operand-aware** measure counts a scorable Tier C gloss as consistent with the reference if the original measure accepts it OR
   its value equals a literal the reference solution uses as an operand (`distractor.ref_literals`). Does it hold on fresh data?
3. Do Coconut's (c2) and CODI's (v2) monitors work on CoLaR out of distribution, and does selective answering with c2 ≥ 1 work?

## System (frozen)
`colar/colar_runner.py` (ColarRunner, bf16, speed 2; `translate_dyn`), byte-identical to A28, with SVAMP (`svamp/svamp_data.frame`)
passed as the data loader; no module replaced. Analysis and prediction scoring in one script, `analyze_a29.py` (written before the
freeze, unlike A28).

## Development
- A28's held-out rows (now development; `a29_a28_results.json`): operand-aware concept precision 67/68 (original 26/68); selective
  answering with c2 ≥ 1 answers 115/200 at 62.61% against 18.82% abstaining; fewest-numbers baseline at the same coverage 52.17%.
- SVAMP fidelity on A16's 100 development problems: 53/100, 6.61 thoughts (`fidelity_svamp_dev.json`).
- Translator on the first 30 development problems (`a29_dev_results.json`): accuracy 14/30; units identified 12/12; decoys 11/11;
  Tier C on 8/14 correct problems; concept 12/22, operand-aware 21/22; distractor units 3/10 on wrong vs 0/12 on right answers
  (p = 0.078); within-stratum AUROC c2 0.625, v2 0.7599; difficulty 0.779; c2 ≥ 1 answers 26/30 (14/26 vs 0/4, p = 0.066).
  On these 30 problems SV3 and SV7 miss their thresholds; the thresholds were set for the planned held-out size.

## Data
Held-out: 200 SVAMP problems from A16's 900 non-development problems, `random.Random(20270111)`, run once in shards of 10.

## Predictions (held-out)
- **SV1** ≥ 95% of Tier R gloss units identified.
- **SV2** Testable constant decoys fail Tier R in ≥ 97%.
- **SV3** Verified (Tier C) units use a distractor more often on wrong than on right answers, one-sided Fisher p < 0.01.
- **SV4** Operand-aware concept precision of scorable Tier C glosses ≥ 85%.
- **SV5** Coconut's monitor: within-stratum AUROC of c2 (reference steps) ≥ 0.55.
- **SV6** CODI's monitor: within-stratum AUROC of v2 ≥ 0.55.
- **SV7** Selective answering: accuracy when c2 ≥ 1 exceeds accuracy when abstaining, one-sided Fisher p < 0.05.

## Threats (declared)
- The operand-aware measure was defined after A28 failed; this round is its first fresh test.
- SVAMP references have one or two steps, so strata are coarse; c2 ≥ 1 may answer most SVAMP problems, leaving few abstentions.
- Same author; one model.
