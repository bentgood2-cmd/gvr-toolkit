# Amendment 11 — occurrence-level twins and operand coverage

Written 2026-12-15 UTC after Amendment 10's confirmatory run (K1–K7 final), BEFORE any code for this amendment exists.
A10's held-out rows are now development data.

## Motivation (from A10)
All nine unidentified gloss units and both passing decoys in A10 involved an operand the twins could not edit informatively:
a number that appears twice in the question (never edited), padding such as (1 − 1), or edits whose prediction was negative or
fractional. In A10's data, 13 of 77 correctly answered problems contain a repeated number.

## Translator (changes from A10; everything else as A10 with DEVNOTE_A10, including consistent-position tracking)
- **Occurrences as operands.** Each occurrence of a number in the question is its own operand (two "5"s are two operands).
  Expressions are built over occurrences plus the constants {2, 7, 12, 24, 60, 100}° (constants equal to any question value dropped).
- **No self-cancelling padding.** A node whose two children are the same operand under − or ÷ is not generated.
- **Top 15** expressions per lens number N (occurrences add near-duplicates), same ranking as A9/A10.
- **Twins per occurrence.** Two twins per occurrence (first two deltas of (+1, +2, +3, −1, +4, +5, −2, +10) keeping it positive),
  editing only that occurrence, shared by all candidates.
- **Operand coverage (new Tier R condition).** Every question operand of E must have at least one informative change twin.
  Tier R also keeps A10's conditions: ≥ 2 informative change twins and one set of positions that reads every informative
  prediction (change and invariance). Tier C adds mediation on at least one change twin, as in A10.
- **Constant decoy.** Replace the first operand of E that has an informative change twin for E by an equal constant. Testable if the
  decoy has ≥ 2 informative change twins; it must fail Tier R.
- Functional classes as A10, with occurrences as the random-substitution variables.

## Scoring (reference solutions only here)
As A10: a change twin is scorable if the edited value appears exactly once in the question and exactly once as a literal input of the
reference program; concept-correct if one reference step with value N, re-executed under every scorable edit, equals the predictions.

## Data
150 held-out problems sampled from the GSM8k test indices not used by dev (0–299) or A7–A10 (369 remain), `random.Random(20261225)`
(`splits_a11.json`), run once. Development on dev problems 0–299.

## Predictions (held-out)
- **L1** ≥ 95% of Tier R gloss units (problem, value, own positions) are identified (A10: 86.76%).
- **L2** Concept precision of scorable Tier C glosses ≥ 95% (A10: 74/74).
- **L3** Concept precision of scorable Tier R glosses ≥ 90% (A10: 91.67%).
- **L4** Tier C glosses on ≥ 40% of correctly answered problems (A10: 46.75%).
- **L5** Testable constant decoys fail Tier R in ≥ 97% of cases (A10: 97.3%).
- **L6** Among correctly answered problems containing a repeated number, ≥ 20% have a Tier R gloss that uses an occurrence of a
  repeated number as an operand. (Small n expected, about 13 problems; declared.)

## Threats (declared)
- Same expression grammar; occurrence atoms multiply near-duplicate expressions, which top-15 may truncate.
- Editing one occurrence of a repeated number changes the question's meaning in ways a reader may find odd ("5 pails … 6 liters").
- L6 rests on few problems; its interval will be wide.
- Same author; CPU budget limits the set to 150 problems.
