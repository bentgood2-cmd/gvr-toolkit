# Amendment 31 — CoLaR on GSM-Plus: the answerability blind spot on a third model

Written 2026-12-25 UTC after Amendment 30, before CoLaR has been run on any held-out item of `splits_a31.json`.

## Question
A25 found that neither Coconut's nor CODI-GPT2's monitor flags questions that cannot be answered (GSM-Plus "critical thinking": a
needed number is removed). Does that hold on CoLaR, and do Coconut's monitor and selective answering work on CoLaR on fresh
GSM-Plus text ("numerical substitution")?

## System (frozen)
`colar/colar_runner.py` byte-identical to A28–A30 (ColarRunner, bf16, speed 2; `translate_dyn`), with A25's GSM-Plus frame
(`gsmplus_selective/gsmplus_all.py`; critical-thinking gold `#### nan`) passed as the data loader. Analysis and prediction scoring in one
script, `analyze_a31.py`; strata = the question's number count (gold-free, as A25).

## Predictions are set from earlier rounds, not from development
After A30, where predictions revised on a 40-problem development run failed, the thresholds below come from A25, A28 and A29 only.
The development run (20 seeds × 2 types; `a31_dev_results.json`) checked only that the pipeline runs: on 20 answerable items it gave
c2 0.7308 within strata, 4/10 answered vs 1/10 abstained (p = 0.15), critical-thinking items answered 12/20, answerable-vs-unanswerable
AUROC 0.4675, units 4/4, decoys 1/1. No prediction was changed after it.

## Data
Held-out: 100 of A25's 200 held-out GSM8k seeds (`random.Random(20270113)`), each giving its numerical-substitution and its
critical-thinking item (200 items), run once in shards of 10.

## Predictions (held-out)
- **PL1** Coconut's monitor on CoLaR: within-stratum AUROC of c2 on answerable items ≥ 0.60.
- **PL2** Selective answering: accuracy when c2 ≥ 1 exceeds accuracy when abstaining, one-sided Fisher p < 0.01.
- **PL3** Unanswerable questions are not flagged: AUROC of c2, answerable against critical-thinking items, lies in [0.40, 0.60].
- **PL4** ≥ 95% of Tier R gloss units identified (correct answerable items).
- **PL5** Testable constant decoys fail Tier R in ≥ 97%.

## Threats (declared)
- 100 answerable items give about 30–45 correct ones; PL4 and PL5 rest on few units.
- CoLaR has seen none of these texts, but it has been run (A28, A30 or fidelity) on the GSM8k originals of 52 of the 100 held-out seeds.
- Same author; one model.
