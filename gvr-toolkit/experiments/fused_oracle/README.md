# Fused oracle: cross-checking code, mathematics and physics

Code and data behind the paper *Fused Oracles: Cross-Checking Code, Mathematics and Physics*.

- `PREDICTIONS.md`: the five predictions, written before the study ran.
- `fused_oracle.py`: the prototype. Seven hand-built claims (five planted errors) through
  symbolic, numeric, units, code and simulation checks.
- `mutation_study.py`: every single-edit mutant of 20 mechanics formulas (212 errors),
  judged by checks grouped by their source of truth. Writes `study_results.json` and
  `study_rows.json` (one row per mutant).

Run from this folder: `python fused_oracle.py`, `python mutation_study.py`
(needs `sympy`, `scipy`, `numpy`).

Headline: units caught 67 %; two worked examples per formula caught 100 %, as did
simulation on the 138 errors it could test; fusing added nothing against random edits.
Three of five predictions failed. Fusion's value shows on structured errors (true only on
part of the domain, implementation errors, shared misconceptions), demonstrated by the
prototype's hand-built cases.
