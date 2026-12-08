# Study 7 pre-registration: which limits catch a dropped term?

Written 2026-12-08, before any mutant was generated or scored.

## Why
In Study 6 the one real error type (a dropped term) passed the limit check because the two limits chosen for that
body, the added part's mass or size going to zero, were exactly the limits in which the dropped term vanishes. Two
other limits would have caught it (post hoc). Study 7 tests, on planted errors of that type, whether hand-chosen
"remove a part" limits are systematically weaker than limits chosen mechanically.

## Corpus
All 122 verified references of Studies 3, 4 and 6 (`problems3.py`, `problems4.py`, `problems6.py`), parsed as
in those studies. 71 of them carry hand-chosen limits stated before those studies ran (20, 17 and 34).

## Errors: term omission
For every sum (sympy `Add` node) in a reference's expression tree, and every term of that sum, one mutant drops
that term. Duplicates (same expression) are merged. A mutant counts as an error if its relative error exceeds
0.5 % anywhere in the 2,000 full-domain points used by Studies 3 to 6; mutants within 0.5 % everywhere are
equivalent and excluded. Mutants that are undefined or complex at some ground-truth points stay in (most checks
catch them trivially), and their number is reported.

## Limit strategies
Every strategy uses the procedure the stated limits already use: one parameter is set to 1e-7 times the lower
end of its typical range (limit 0) or 1e7 times the upper end of its full range (limit infinity), the others are
drawn from their typical ranges (5 draws, seed fixed), and a candidate fails if its ratio to the expected
limiting value differs from 1 by more than 1e-3 at any draw (or it is undefined there). The expected value is
the reference's value at that point, standing in for the known answer of the reduced problem. Only the choice
of limits differs:
- **S1 stated**: the hand-chosen limits of Studies 3, 4 and 6.
- **S2 zeros**: every parameter to 0, one at a time.
- **S3 zeros and infinities**: S2 plus every dimensional parameter to infinity (dimensionless parameters such
  as angles and friction coefficients get no infinite limit).
A limit is skipped for a problem when no draw satisfies the problem's constraint with that parameter at its
extreme. Units (dimensional analysis, as in Studies 3 to 6) is scored for comparison.

## Hypotheses
- **H1** Units catch at most 5 % of mutants (a dropped term has the same dimensions as the sum).
- **H2** On the 71 problems with stated limits, S3 catches more mutants than S1 (one-sided exact McNemar test,
  p < 0.05).
- **H3** On those problems, S1 catches fewer mutants than limits drawn at random from S3's pool, the same number
  per problem as S1 has (point estimate below the exact mean over all such draws).
- **H4** S3 catches at least 90 % of all mutants.
- **H5** S3 raises false alarms on at most 2 % of the correct model answers of Studies 3, 4 and 6 (the extremes
  lie outside the stated domains, where a correct-in-domain answer may differ).
- **H6** Adding infinite limits to zero limits (S3 over S2) raises detection by at least 5 percentage points.

Supported if the point estimate meets the threshold (H2: if the test is significant). 95 % intervals:
Clopper-Pearson for rates, and a bootstrap over problems (2,000 resamples, seed fixed) for differences, since
mutants of one problem are not independent.

## Also reported (descriptive, not tested)
Which strategies catch the 7 real global errors of Studies 3, 4 and 6; the number of limits each strategy
evaluates per problem (its cost); catch rates by study.

## Limitations stated in advance
S2 and S3 assume the answer of every reduced problem is known, a stronger assumption than S1's few chosen
limits. Term omission is one error type; it was chosen because it is the type Study 6 found, not because it is
the most common.


## Corrections after an independent audit (2026-12-08, after the first write-up)
An independent agent audited the code against this file. Three defects changed the reported numbers and were
fixed; the corrected numbers are the ones reported, and no verdict changed.
- Dropping a term used a whole-tree replacement, which dropped it from every identical copy of a repeated sum
  (16 of the 350 first-run errors). Each error now drops one term from one occurrence: 370 errors, not 350.
- Two stated limits whose targets lie exactly on a strict constraint boundary failed the constraint at every draw
  and were skipped, contrary to "every strategy uses the procedure the stated limits already use". They are now
  approached from inside (factor 1 - 1e-7). Hand-chosen limits: 173 of 283 became 184 of 300.
- Units counted a planted error that collapsed to the constant 0 as a catch. It is now undecidable, not a catch:
  units 7 of 350 (2 %) became 0 of 370.
Also noted: infinite stated limits use the full range times 1e7 as stated above, where studies 3 to 6 used the
typical range; this affects 5 limits and was left as specified here.
