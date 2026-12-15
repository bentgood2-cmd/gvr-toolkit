# Amendment 12 — are reference misses alternative routes? A route-validity judge with a measured false-positive rate

Written 2026-12-15 UTC after Amendment 11's confirmatory run (L1–L6 final), BEFORE the held-out set below has been run.

## Disclosed before this pre-registration (all on development data: A10 and A11 held-out rows, now dev)
- `route.py` (scoring only) was written and calibrated on A10/A11 rows. Three versions were tried:
  1. completion over question values and reference literals, ≤ 3 extra operands: glosses that match a reference step were
     route-valid only 64–75% of the time (long solutions need more operands); control 14–18%;
  2. adding the reference's intermediate results (except the final answer) as atoms: matched glosses 87–91%, all 24 reference
     misses (15 + 9) route-valid, control 30–33%;
  3. adding "no undo" (no spine value equal to a proper part of the gloss; reject if the answer is a proper part): control 27–29%,
     misses still 24/24, Tier C 83–89%. **Version 3 is frozen.**
- A known permissive case remains (distributed cancellation, e.g. (y × R) − (125 × R)); `test_route.py` reproduces it. Route
  validity is therefore interpreted only against the control's rate.

## Translator
`audit11.py` exactly as frozen in `MANIFEST_A11.sha256` (occurrence-level twins, operand coverage, Tier R / Tier C).

## Scoring (reference solutions used only here)
- **Concept** as A11.
- **Route validity** (`route.py` v3): a gloss y = E(x) is route-valid if a completion F(y, atoms) with ≤ 3 extra operands, atoms =
  distinct question values (substituted), reference literals that are not question values (fixed) and reference intermediates except
  the final answer (re-executed), reproduces the reference answer at the real values and at 4 random substitutions
  (`random.Random(12)`, integers 2–50), with no spine value equal to a proper subexpression of E.
- **Control**: candidates with ≥ 2 informative change twins that fail tracking on them (behaviourally refuted).
- **Misses**: scorable Tier R glosses with concept = False.

## Data
150 held-out problems sampled from the GSM8k test indices not used by dev (0–299) or A7–A11 (219 remain),
`random.Random(20261226)` (`splits_a12.json`), run once.

## Predictions (held-out)
- **M1** ≥ 80% of misses are route-valid.
- **M2** The misses' route-valid rate exceeds the control's: one-sided exact binomial test of the misses' count against the
  control's observed rate, p < 0.01. (Counted as falsified if there are fewer than 5 scorable misses.)
- **M3** The control's route-valid rate is ≤ 35%.
- **M4** Among Tier C glosses for which concept or route is scorable, ≥ 95% are concept-correct or route-valid.
- **M5** ≥ 95% of Tier R gloss units are identified (replicates L1).
- **M6** Testable constant decoys fail Tier R in ≥ 97% of cases (replicates L5).
- **M7** Tier C glosses on ≥ 35% of correctly answered problems.

## Threats (declared)
- Route validity is permissive (≈ 28% of refuted candidates pass on dev); a route-valid gloss is evidence, not proof, of a valid step.
- Substitution is per distinct value: a word that coincides with a question number ("twice" vs "2 hours") moves with it.
- The control (refuted candidates) may differ from misses in ways other than correctness (e.g. expression size).
- Same author; the scorer was designed after seeing which glosses missed.
