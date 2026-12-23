# Amendment 17 — a gold-free distractor check: units

Written 2026-12-21 UTC after Amendment 16's confirmatory run (S1–S8 final), BEFORE the held-out set below has been run.

## Question
A16 found that verified thoughts on SVAMP's wrong answers mostly compute with a number the question never needed, but detecting
such a number needed the reference solution. Can a check that reads only the question text and the verified gloss find them?

## Held-out set, reserved first
200 SVAMP problems that have never been run through CODI-Llama (from A16's GPT-2 held-out set, excluding A16's Llama set and the dev
100), `random.Random(20261231)` (`splits_a17.json`). Their text was excluded from all rule development below.

## Disclosed before this pre-registration (development: the other 800 problems' text; A16's rows, now dev)
Number-level rules against reference-based distractor labels on the 800 development problems (base rate of distractors ≈ 23%):
R0 head noun after the number not in the question sentence, precision 0.322 / recall 0.486; R1 clause overlap 0, 0.253 / 0.100;
R2 R1 with another number overlapping, 0.313 / 0.094; R3 overlap below the problem's maximum, 0.344 / 0.462; R4 R3 and head not in
question, 0.409 / 0.253; R5, 0.313 / 0.094. All weak; none is used.
**Unit check** (`units.py`): unit of a number = (head noun, of-word); a + or − node of a gloss joining two different known units is a
**unit mismatch**; × and ÷ make the unit unknown. v1 took the first content word as the head; on A16's GPT-2 rows it flagged 60/138
verified units on wrong answers vs 20/92 on right ones, and 48/80 flagged units used a reference distractor. v2 (frozen) takes the
last word of the noun phrase ("19 red peaches" → peach), allows different heads when the question names both (comparisons), and
compares of-words only when the question names exactly one of them: 52/138 vs 19/92 on GPT-2, 47/71 precision; Llama 120:
10/24 vs 3/20, 12/13 precision. Monitor v3 = v2 − (verified units with a unit mismatch): AUROC 0.640 → 0.665 (GPT-2), 0.631 → 0.681
(Llama); MH OR for a mismatched unit present 0.44 (0.25–0.78) on GPT-2. A unit test then found the singulariser turned "peaches" into "peache" (consistently, so no verdict changed); it was fixed to handle -ches/-shes plurals and every number above was re-measured unchanged. Known blind spots: same-unit distractors ("95 blocks − 20
blocks") and sums whose question names a broader category ("snakes + alligators" asked about animals).

## System (frozen)
CODI-Llama-3.2-1B; `audit16.py` (gate-free A11 loop; A16); `units.py` v2 (`test_units.py`); monitor statistics from
`codi_gpt2/monitor_stats.py`; `monitor_v3.py`; reference-based distractor labels from `svamp/distractor.py` (scoring only).

## Predictions (held-out, CODI-Llama)
- **U1** Verified units on wrong answers have a unit mismatch more often than on right answers: one-sided Fisher exact p < 0.05.
- **U2** ≥ 60% of verified units with a unit mismatch use a reference distractor.
- **U3** AUROC of v3 exceeds AUROC of v2.
- **U4** MH odds ratio (by reference steps) of correctness for "a verified unit with a unit mismatch is present" is < 1.
- **U5** Replication of A16: verified units on wrong answers use a reference distractor more often than on right answers,
  one-sided Fisher exact p < 0.01.
- **U6** Replication of A15/A16: MH odds ratio for "refuted value present" has a 95% CI upper bound < 1.

## Threats (declared)
- The rule was designed after reading A16's examples; only this held-out set is confirmatory.
- The unit check misses same-unit distractors and needs no lexicon of categories, so it under-detects.
- Few problems will contain a mismatch; U4 is a point estimate for that reason.
- Same author; one model; SVAMP only.
