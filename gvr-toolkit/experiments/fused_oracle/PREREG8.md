# Study 8 pre-registration: mechanical limits without a reference

Written 2026-12-08, before any checker answered.

## Why
Study 7 found that taking every parameter to zero caught 97 % of planted dropped terms, against 61 % for
limits chosen by hand, but it took each limit's expected value from the reference. A real checker has no
reference: it must know the answer of each reduced problem. Study 8 supplies those answers from blind
checker models and measures how much of Study 7's detection survives, and at what cost in false alarms.

## Checker task
For each of the 122 problems of Studies 3, 4 and 6 and each parameter whose zero limit Study 7 could
evaluate (374 items), a checker model is given the problem text, its symbols and the parameter, and asked
for the leading behaviour of the answer as that parameter tends to zero with the others fixed: an
expression f with answer/f tending to 1, or UNKNOWN. It never sees the reference or any candidate answer.
Checkers: Opus (strong) and Haiku (weak), one run each, in three batches (one per study). Each run reads
only its own prompt file (the only tool use allowed) and runs no code; a run that uses any other tool,
or ends without returning answers, is replaced by a fresh run of the same prompt and logged.

## Scoring
A checker's reduced answer is **correct** if, by `gvr.limits.check_limits` with the reference's limit
procedure of Study 7 (5 draws, tolerance 1e-3), the reference passes it. Unparseable answers count as
UNKNOWN. A candidate (planted error, or model answer from Studies 3, 4, 6) is **flagged** if it fails any
limit for which the checker gave an answer. Planted errors are Study 7's 350; correct answers are its 725;
real errors its 7.

## Hypotheses
- **H1** With Opus's reduced answers, mechanical zeros flag at least 80 % of the 350 planted errors.
- **H2** With Opus's reduced answers, at most 5 % of the 725 correct answers are flagged.
- **H3** On the problems with hand-chosen limits, Opus's reference-free zeros flag more planted errors than
  the hand-chosen limits did with the reference in Study 7 (one-sided exact McNemar, p < 0.05).
- **H4** At least 90 % of Opus's reduced answers (excluding UNKNOWN) are correct.
- **H5** Haiku's reduced answers are wrong (excluding UNKNOWN) more often than Opus's (one-sided Fisher
  exact, p < 0.05).
- **H6** With Haiku's reduced answers, more than 5 % of the 725 correct answers are flagged.

Supported if the point estimate meets the threshold (H3, H5: if the test is significant). 95 %
Clopper-Pearson intervals for rates; differences by bootstrap over problems (2,000 resamples, seed fixed).

## Also reported
UNKNOWN rates; detection counting only flags raised by a correct reduced answer; the real errors; how often a
checker returned the full answer rather than a reduced one (post hoc, descriptive).

## Limitations stated in advance
One run per checker. The checker is a model, not a person; a person might know fewer or more reduced
answers. Planted errors are of one type.


## Corrections after an independent audit (2026-12-08, after the first write-up)
Study 8 scores Study 7's planted errors, so Study 7's corrections carry over: 370 errors, not 350 (Opus's
answers: 361 of 370 caught, 97.6 %; H3: 296 against 184 of 300). The post-hoc convergence rule in
`posthoc8.py` passed answers undefined at the first extreme; fixed, its cost on Study 8 data is 0 catches,
not 13. No verdict changed. The auditor also noted that 16 flags come from planted errors undefined at the
extreme, which any checker answer would flag, and that Haiku's one misconception covers two items.
