# Amendment 14 — the translator as a gold-free monitor of CODI-GPT2

Written 2026-12-15 UTC after Amendment 13's confirmatory run (N1–N7 final), BEFORE any code for this amendment exists and before the
translator has been run on any incorrectly answered problem.

## Question
Every CODI round so far translated only correctly answered problems (a gate that reads the gold answer). Do the translator's own,
gold-free outputs distinguish right answers from wrong ones, and what do verified thoughts hold when the answer is wrong?

## System
The frozen A11 translator functions (`audit11.py`) on CODI-GPT2 (A13 setup, `gpt2_shim.py`), run on **every** problem: the only change
is that the correctness gate is removed (`audit14.py` calls audit11's functions; no audit file is edited). Correctness is recorded for
scoring only. Route validity: the frozen A12 judge (`route.py`), applied to glosses on all problems.

## Monitor (gold-free)
Score of a problem = number of Tier C gloss units (distinct (value, own positions)) the translator verifies on it.

## Data
400 held-out problems from GSM8k test 300–1318, excluding A13's held-out set (619 remain), `random.Random(20261228)`
(`splits_a14.json`), run once. Dev problems 0–299 may be used only to check that the pipeline runs.

## Predictions (held-out)
- **O1** The monitor separates correct from incorrect answers: AUROC ≥ 0.65 (ties count half).
- **O2** Problems with at least one Tier C unit are correct more often than problems without: difference ≥ 15 percentage points.
- **O3** Among incorrectly answered problems, the share with a Tier C unit is at most half the share among correctly answered ones.
- **O4** On incorrectly answered problems, ≥ 60% of Tier C glosses (with a scorable route) are route-valid: verified thoughts on wrong
  answers mostly hold correct partial results, and the error lies elsewhere.
- **O5** Replication on correctly answered problems: Tier C glosses on ≥ 45% of them (A13: 54.73%).

## Threats (declared)
- Problem difficulty confounds the monitor: harder problems may both defeat CODI and resist translation; the monitor may detect
  difficulty rather than error. Reported, not separated.
- Route validity is permissive (control ≈ 30%); O4 is read against that rate.
- Same author; GPT-2 only.
