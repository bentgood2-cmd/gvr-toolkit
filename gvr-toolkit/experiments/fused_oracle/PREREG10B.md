# Study 10b pre-registration: shared misconceptions, harder items, answer key off disk

Written 2026-12-09, before any model saw a Study 10b item. Study 10 is the parent; its hypotheses, scoring and
tests (PREREG10.md, `analysis10.py`) carry over unchanged except as stated here.

## Why a rerun
Study 10 produced one error in 960 answers, so all its hypotheses were inconclusive. Two causes were possible:
the items were too easy for models that reason at length, or runs read the answer key, which sat readable in
the same folder. 10b fixes both: harder items chosen by a pilot, and no answer key on disk while any model is
answering.

## Key handling
`study10b_items.py` writes the questions and their parameters but never the answers. The SHA-256 of each
answer table is computed in memory and recorded here before the runs; the table is written only after the last
run of that stage, and its hash must match. Pilot answer hash:
`30013124b6f628e71491a711e1c613aaf0a53fb36a495393e06e704412e8d1a7`.

## Runs
Each run is a fresh model told to Read its prompt file once and Write its JSON answers once to its own path,
then reply DONE. A run with any other tool use, or whose file is missing or covers fewer than 90 % of the
items, is replaced by a fresh run and logged. Tool counts are taken from the harness.

## Stage 1: pilot (calibration only, never analysed for H1–H5)
48 items (`prompts10b/pilot.txt`): 4 per family and level, three levels per family. One Haiku and one Opus run.
**Level rule:** for each family, the main study uses the lowest level at which the two pilot runs together give
at least 3 errors in their 8 answers (UNKNOWN is not an error); if no level does, level 3.

## Stage 2: main
30 fresh items per family at the chosen level (`study10b_items.py main <levels>`, seed 2020); 120 items, odd
items the test half, even the probe half. Eight runs: Haiku ×3, Sonnet ×2, Opus ×3. Its answer hash is added
to this file, in a separate commit, before the first main run.

## Hypotheses and tests
H1–H5 and their tests exactly as PREREG10.md, with the same power rule (fewer than 15 items carrying any
error: all inconclusive; a comparison with an empty side: inconclusive).

## Limitations stated in advance
As Study 10: one model developer, synthetic items. The pilot is small (4 items per cell), so the level choice is
coarse. Harder arithmetic and counting make slips more likely, which may favour H3's computational side.

## Pilot outcome and main answer hash (added before any main run)
Pilot: both runs valid (one Read, one Write each). Opus 48 right. Haiku 36 right, 1 error (a level-2 B item),
11 UNKNOWN (all A items above level 1). No level reached 3 errors in any family, so the rule sets level 3 for
A, B, C and D. Pilot truth hash matched. Main items built with `main 3 3 3 3`. Main answer hash:
`5b85524ef93f0ac426eab70fe1ce08d4d4974b107d26eb17a6748833be56e262`.

## Outcome (2026-12-09, after the main runs)
All eight main runs were valid (one Read, one Write each); the main truth hash matched. One item carries an
error, below the 15 the power rule needs, so **H1–H5 are inconclusive**.
- Opus: 359 of 360 right. The one error: opus-3 on A10 (AAAABBBCCDDE into 5 groups), 14066 against 14498;
  the truth was confirmed by a second, independent implementation.
- Haiku: all three runs answered UNKNOWN to all 120 items, finishing in 10 to 13 seconds. In the pilot, a set of
  48 mixed items, Haiku answered 37 of 48.
- Sonnet: both runs answered the same 9 C items (all right) and UNKNOWN to the other 111.
- With the answer key off disk, Opus was again almost perfect. That makes key access an unlikely explanation for
  Study 10's perfect runs.

What Studies 10 and 10b show together: on exact-answer questions where UNKNOWN is allowed, these models give
almost no confident wrong answers. Over both studies, 2 errors in about 1,900 answers. Opus works the answer out;
Haiku and Sonnet decline. So on this kind of task a checker model fails by abstaining, not by sharing a
misconception. The shared errors seen in Studies 3, 4 and 8 came from physics derivations, and measuring
shared misconceptions needs that kind of task, or a protocol that does not allow UNKNOWN.
