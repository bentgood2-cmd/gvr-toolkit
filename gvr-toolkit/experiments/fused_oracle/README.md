# Fused oracle: cross-checking code, mathematics and physics

Code and data behind the paper *Fused Oracles: Cross-Checking Code, Mathematics and Physics*.

- `PREDICTIONS.md`: the five predictions, written before the study ran.
- `fused_oracle.py`: the prototype. Seven hand-built claims (five planted errors) through
  symbolic, numeric, units, code and simulation checks.
- `mutation_study.py`: every single-edit mutant of 20 mechanics formulas (212 errors),
  judged by checks grouped by their source of truth. Writes `study_results.json` and
  `study_rows.json` (one row per mutant).

- `PREREG2.md`: study 2's six hypotheses, written before it ran.
- `study2.py`: 99 systematically generated structured claims in three classes
  (approximations stated as exact, identities true only under hidden assumptions,
  idealised models against richer behaviour). Writes `study2_results.json`.
- `correlation.py`: post-hoc correlation (phi) of misses between checks, labelled as
  post hoc because the pre-registered statistic turned out to be capped.

Run from this folder: `python fused_oracle.py`, `python mutation_study.py`,
`python study2.py`, `python correlation.py` (needs `sympy`, `scipy`, `numpy`, `mpmath`).

Study 2 headline: on 73 structured errors, units, worked examples and in-regime tests
together caught 11 %; adding one check with a different source of truth raised that to
96 %. Checks sharing a source missed almost the same errors (phi 0.72 to 1.00).

Study 1 headline: units caught 67 %; two worked examples per formula caught 100 %, as did
simulation on the 138 errors it could test; fusing added nothing against random edits.
Three of five predictions failed. Fusion's value shows on structured errors (true only on
part of the domain, implementation errors, shared misconceptions), demonstrated by the
prototype's hand-built cases.
