# Amendment 10 — deviations found on dev, fixed before the held-out freeze

Written 2026-12-15 UTC after dev runs on dev problems 200–234 and BEFORE any held-out problem was run.
`PREREG_AMENDMENT_10.md` and `splits_a10.json` are unchanged (hashes in `MANIFEST_A10_pre.sha256`). Predictions K1–K7 are unchanged.

## D1 — constant decoy must replace an edited operand
Dev problem 200 ("5 pails … 6 pails … 5 liters"): 5 appears twice, so no twin edits it. The decoy replaced that 5 and was
observationally identical to the gloss, yet counted as testable. Fix: the decoy replaces the first question-number operand of E
that some twin edits (no such operand → no decoy, untestable). This is the pre-registration's stated intent ("predicts no change
when x is edited"). Regression test in `test_a10.py` (fails on the old function, passes on the new).

## D2 — tracking at a consistent set of positions (the declared "some carrier" threat)
Dev problem 224: two different quantities both equal 90 (3 × 30 in thoughts 1–2, 18 × 5 in thoughts 4–5). Under "some carrier
reads p", each gloss, and each one's constant decoy, passed on the other quantity's thoughts. Amended rule (primary):
- S_ch = carrier positions that read E's prediction on **every** informative change twin; S = those of S_ch that also read N on
  every informative invariance twin. Tier R requires ≥ 2 informative change twins and S non-empty; S is the gloss's own carriers.
- K7's denominator ("tracks all change twins") uses S_ch non-empty; its numerator uses S non-empty.
- Since a gloss now names its own carriers, K5's unit is (problem, value, own carrier set); the per-value version is also reported.
- Mediation is unchanged (per value and change twin, patching every carrier of N).
The frozen rule is still computed on every row (`*_orig` fields) and reported as a sensitivity analysis.
Regression test in `test_a10.py` on problem 224's readings (the decoy passes under the original rule, fails under the amended one).

## Dev numbers at freeze (35 problems, 20 correct; informational, not confirmatory)
Tier R on 65% of correct problems, Tier C 45%; concept precision 94.4% (R), 91.7% (C); identified 16/16; decoys rejected 18/18;
invariance given change 62.5%.
