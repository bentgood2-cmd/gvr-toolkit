# Study 6 pre-registration: generated problems no one has seen

Written 2026-12-08, before any model answered.

## Why
Studies 3 to 5 found real model errors rare (6 in 806) on problems that appear, in some form, in textbooks and
libraries. Study 6 generates problems procedurally so their answers cannot be recalled: 12 composite rigid
bodies (a disk with an off-centre hole pivoted at its centre or rim, L- and T-shaped pairs of unequal rods, a
pendulum whose bob turns freely on its axle, a half-disk with a point mass, and so on), each with three
questions: moment of inertia about the pivot, small-oscillation period, and maximum angular speed after
release with the centre of mass level with the pivot. 36 problems (`problems6.py`).

## References
Assembled from parts, and each checked (`verify6.py`) against direct numerical integration of the body's mass
distribution built from its geometry alone, with the period and angular speed measured by simulating the
pendulum: all 36 agree to better than 1e-4.

## Generators, ground truth, checks
As studies 3 and 4: Haiku twice, Sonnet, Opus; answer only, no working, no tools (`agent_prompt6.txt`). Wrong:
relative error above 0.5 % anywhere in 2000 full-domain points. Checks: units, limits (a stated part's mass or
size to zero), consensus, majority vote (added to the harness and self-tested before collection), two worked
examples, typical and full-domain tests, symbolic equality.

## Hypotheses
- **H1** At least 10 % of answers are wrong.
- **H2** Units catch at most 30 % of wrong answers.
- **H3** Two worked examples catch at least 90 %.
- **H4** Reference-free checks (units, limits, majority) catch at least 70 %, with false alarms on at most 5 % of correct answers.
- **H5** At least 10 % of wrong answers are shared with another run.
- **H6** Haiku's error rate is higher than both Sonnet's and Opus's.

Supported if the point estimate meets the threshold; 95 % Clopper-Pearson intervals reported.

## Stopping and replacement rules
Fewer than 10 wrong answers after four runs: two more Haiku runs, once; still fewer than 10: H2 to H5 untested.
A run that ends without returning answers is replaced, not re-prompted.

## Harness changes made before collection
Majority vote added; a fallback for round worked-example values when the original patterns cannot meet a
constraint (used only where needed, so studies 3 and 4 reproduce unchanged). Self-test: references pass
everything; six planted errors all flagged wrong; no check except any-disagreement consensus false-alarms.

## Deviations (recorded during the run, before scoring of the affected runs)
- haiku-B and its replacement haiku-C ended without returning answers; both replaced per the rule (haiku-D). Probable cause: the prompt's "do not use any tools" line also suppresses the report hand-back; prompt kept unchanged for comparability.
- To save time, the two stopping-rule Haiku runs (haiku-E, haiku-F) were launched together with haiku-D, before the fourth run was scored. They are used only if the stopping rule triggers on the first four delivered runs (haiku-A, haiku-D, sonnet, opus).
- First four delivered runs (haiku-A, haiku-D, sonnet, opus): 2 wrong of 144, so the stopping rule triggered: two more Haiku runs. haiku-F counts as the first. haiku-E ended without answers; its replacement haiku-G was stopped by an API rate limit before answering; replaced by haiku-H (same prompt, fresh agent).
