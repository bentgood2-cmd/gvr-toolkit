# Amendment 10 — identifiable glosses for CODI: shared twins, invariance tests, two acceptance tiers

Written 2026-12-15 UTC after Amendment 9's confirmatory run (J1–J6 final), BEFORE any code for this amendment exists.
A9's held-out rows are now treated as development data; the calibration below uses them.

## Motivation (from A9)
- Identifiability: A9 edited only the first operand of an expression, so expressions agreeing on that operand
  ("24° × 5", "(4 × 5) × 6", "(4 × 6) × 5") were all accepted.
- Coverage: in A9, 58 of 89 correct problems had a candidate whose first twin tracked, but mediation (required on two twins) cut
  acceptance to 26.

## Translator (no reference solution, no explicit program)
- **Generate.** As in A9 (expressions over the question's numbers plus constants {2, 7, 12, 24, 60, 100}°, one to three operands,
  + − × ÷, constants equal to a question number dropped), but keep the top **10** per lens number N (same ranking).
  Carriers = every thought whose lens reads N.
- **Shared twins.** For every question number x that appears exactly once in the question, two twins: x + d for the first two
  d in (+1, +2, +3, −1, +4, +5, −2, +10) with x + d > 0. Twins are built once per problem and reused by every candidate.
- **Predictions.** For candidate E and twin (x → x′): prediction p = E with x replaced by x′. The twin is a **change twin** for E if
  x is an operand of E and p ≠ N, an **invariance twin** if x is not an operand of E (p = N). A twin is **informative** for E if p is
  a positive integer (change) or p = N (invariance); otherwise it is skipped for E.
- **Tracking.** E passes an informative twin if some carrier position of the twin reads p (lens top-1, before projection).
- **Mediation** (per value N and change twin): patching the twin's fed latents at the carriers into the base run gives the twin's
  own answer, and the twin's answer differs from the base answer.
- **Tier R (readout gloss):** E has ≥ 2 informative change twins and passes tracking on every informative twin (change and invariance).
- **Tier C (causal gloss):** Tier R, and mediation holds on at least one of E's change twins.
- **Functional classes.** Two expressions are equivalent if they give the same value (to 1e-6 relative) at 3 random substitutions
  of the question numbers (`random.Random(10)`, integers 2–50; constants fixed). A value N is **identified** if all its Tier R
  glosses fall in one class.
- **Planted wrong gloss (constant decoy).** For each Tier R gloss, replace its first question-number operand x by a constant equal
  to x (same value at base, but it predicts no change when x is edited). The decoy is **testable** if it still has ≥ 2 informative
  change twins; it must fail Tier R.
- The translator reads no reference solution and no gold value.

## Scoring (reference solutions used here only)
- **Concept precision:** a gloss is scorable if at least one of its change twins edits a number that is an unambiguous literal input
  of the reference program. It is correct if some reference step j with value N, re-executed under each scorable change twin's
  edit, equals E's prediction on **every** scorable change twin.
- Rates are over correctly answered problems; Wilson 95% intervals.

## Data
150 held-out problems sampled from the GSM8k test indices not used by dev (0–299), A7, A8 or A9 (519 remain),
`random.Random(20261224)` (`splits_a10.json`), run once. Development on dev problems 0–299.

## Predictions (held-out)
- **K1** Tier R glosses exist on ≥ 40% of correctly answered problems.
- **K2** Concept precision of scorable Tier R glosses ≥ 80%.
- **K3** Concept precision of scorable Tier C glosses ≥ 85%.
- **K4** Tier C glosses exist on ≥ 25% of correctly answered problems.
- **K5** ≥ 85% of (problem, value) pairs with a Tier R gloss are identified (one functional class).
- **K6** Constant decoys fail Tier R in ≥ 95% of testable cases.
- **K7** Invariance: among candidates that pass tracking on all of their (≥ 2) informative change twins, ≥ 80% also pass all their
  informative invariance twins.

## Threats (declared)
- Same expression grammar as A9; concepts outside it are missed.
- "Some carrier reads p" lets a carrier set satisfy two different predictions if carriers disagree in the twin.
- The lens reads one token; numbers above 999 split into several tokens and cannot be read.
- Mediation requires the edited number to affect the answer only through the carriers (lower coverage, not lower precision).
- Same author; CPU budget limits the set to 150 problems.
