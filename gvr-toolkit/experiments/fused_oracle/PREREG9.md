# Study 9 pre-registration: does a second extreme fix slow convergence, and at what cost?

Written 2026-12-08, before any Study 9 data was generated. Generator seed fixed below.

## Why
In Study 8 every false alarm came from a correct leading behaviour that converges too slowly for one numerical
check at 1e-7. Post hoc, re-checking a failing limit at 1e-12 and failing it only if the deviation had not halved
cut Opus's false alarms from 18 to 6. That rule was found on Study 8's data, so it must be tested on fresh data.
It also has a plausible cost: a wrong answer whose deviation happens to shrink between the two extremes
(a small constant error masked by a slow correction) would pass. Study 9 measures both.

## Data (synthetic, generated after this file is committed; seed 9)
A parameter x goes to zero; x has typical range (lo, hi) with lo uniform in [0.01, 1] and hi = lo times a
uniform factor in [2, 10]; 1 to 3 other parameters y have typical ranges (0.5, 5). L(y) is c times a product of
the y raised to exponents from {-1, -0.5, 0.5, 1, 2}, with c uniform in [0.1, 10]. Three families, 1,000 formulas
each:
- **slow power**: f = L x^a (1 + c (x/hi)^s), a from {-1, -0.5, 0.5, 1, 2}, s uniform in [0.05, 1),
  c uniform in [-0.9, 3] with |c| >= 0.1.
- **fast power** (control): the same with s uniform in [1, 3].
- **log**: f = L (log(hi/x) + c), c uniform in [0.1, 3].
The known answer is the exact leading behaviour (L x^a, or L log(hi/x)). Candidates for each formula:
- **correct**: f.
- **constant error**: k f, k uniform in [0.8, 1.25] with |k - 1| >= 0.01.
- **exponent error** (power families): f (x/hi)^d, d uniform in [0.02, 0.3] with a random sign.

## Rules compared (gvr.limits.check_limits, limit x -> 0, defaults: 5 draws, tolerance 1e-3, eps 1e-7)
- **single**: the default.
- **confirm**: confirm_eps = 1e-12, shrink = 0.5.

## Hypotheses
- **H1** Slow power, correct answers: confirm raises at most half the false alarms of single.
- **H2** Fast power, correct answers: both rules flag at most 1 %.
- **H3** Constant errors, all families: confirm catches at least 95 % of the errors single catches.
- **H4** Exponent errors: confirm catches at least 99 % of the errors single catches.
- **H5** Log, correct answers: confirm removes fewer than 25 % of single's false alarms (it is not expected to
  help with logarithmic convergence).
- **H6** Slow power, constant errors: at least 5 % of the errors single catches pass under confirm (the
  expected cost).

Supported if the point estimate meets the threshold; 95 % Clopper-Pearson intervals reported.

## Decision fixed in advance
confirm_eps stays off by default whatever the result; its documentation will state the measured trade-off.
