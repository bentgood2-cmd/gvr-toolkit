# Study 4 pre-registration: real model errors on less-standard problems

Written 2026-12-08, after study 3 and before any study 4 answer was collected.

## Why
Study 3 produced 2 wrong answers in 252 (both the same shell-rolling error, made by two Haiku runs).
Textbook problems appear to be answered from memory, so study 3 could not test its hypotheses.
Study 4 asks the same questions on 44 less-standard compositions (off-centre pivots, wedges, quadratic drag,
Hohmann transfers, frustum centroids, Biot-Savart on a hairpin, and so on), each reference verified
independently in `verify4.py` (first-principles integrals, solved force/energy equations, or simulation).

## Design
Identical to PREREG3: same generators (Haiku twice, Sonnet, Opus; answer only, no tools), same ground truth
(0.5 % over 2000 full-domain points), same seven checks, same thresholds, same hypotheses H1 to H6, same
stopping rule (fewer than 10 wrong answers after four runs: two more Haiku runs, once). Hypotheses are
deliberately unchanged from study 3, so study 3's outcome cannot have shaped them.

One harness change before collection: a limiting case whose value is zero (Q17, wedge mass to infinity) is
checked as "the answer falls below 0.1 % of its in-regime size", since a relative error against 0 is undefined.
Self-test: references pass every check; six planted errors are all flagged wrong.

If after the stopping rule there are still fewer than 10 wrong answers, H1 to H4 are reported as untested.

## Deviations logged during collection
- Stopping rule triggered (0 wrong in the first four runs); two Haiku runs (C, D) launched.
- Haiku run C finished without delivering its answers (no tools used). As in study 3 it was not re-prompted;
  a fresh Haiku run (E) with identical instructions replaced it.
