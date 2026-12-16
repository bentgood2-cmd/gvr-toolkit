# Amendment 9 — a gold-free translator for CODI: expressions verified by twins inside the problem

Written 2026-12-15 UTC after Amendment 8's confirmatory run (H1–H5 final), BEFORE any code for this amendment exists.

## Disclosed before this pre-registration
On six dev problems (200–205), CODI run without latent tokens wrote `<<expr=value>>` steps, but none of the six programs
reached its own stated answer, so CODI's explicit programs are not used as a readout.

## Translator (no reference solution, no explicit program)
- **Generate.** For every number N that a thought's lens reads (top-1, before projection), list expressions E over the question's
  numbers plus the constants {2, 7, 12, 24, 60, 100}, with one to three operands and the operators + − × ÷, such that E = N.
  Expressions are ranked by fewer operands, then fewer constants, then textual order; the top three per N are candidates.
  Gloss: "the thoughts showing N hold E", carriers = every thought whose lens reads N.
- **Verify, inside the problem.** For a candidate E, build a twin that changes one operand of E that is a question number appearing
  exactly once in the question, by the first delta in (+1, +2, +3, −1, +4, +5, −2, +10) giving E(twin) a positive integer different from N.
  Run CODI on the twin. The gloss passes a twin if
  - **tracking:** some carrier position of the twin reads E(twin), and
  - **mediation:** patching the twin's fed latents at the carrier positions into the base run gives the twin's own answer,
    and the twin's answer differs from the base answer.
  A gloss is **accepted** if it passes two twins built from two different deltas (the second twin uses the next valid delta).
- **Fault (planted wrong gloss).** For each accepted gloss, a decoy expression: E with its perturbed operand replaced by a different
  question number, so the decoy's value differs from N. The decoy must be rejected (it cannot track).
- No reference solution and no gold value is read by the translator.

## Scoring (reference solutions used here only)
- **Value precision:** an accepted E's value N equals some reference intermediate.
- **Concept precision:** additionally, for the first twin, E(twin) equals the reference program's step re-executed with the same
  input change (scorable only when the perturbed number is an unambiguous literal input of the reference program).

## Data
150 held-out problems sampled from the GSM8k test indices unused by A7 and A8 (dev 0–299 excluded), `random.Random(20261223)`
(`splits_a9.json`), run once. Development on dev problems 0–299.

## Predictions (held-out, correctly answered problems)
- **J1** The generator proposes at least one candidate on ≥ 60% of problems.
- **J2** At least one gloss is accepted on ≥ 30% of problems.
- **J3** Value precision of accepted glosses ≥ 90%.
- **J4** Concept precision of scorable accepted glosses ≥ 85%.
- **J5** Decoys are rejected in ≥ 95% of cases.
- **J6** Among candidates that pass tracking on the first twin, the share that also pass mediation is ≥ 60% (A8: 78% with gold programs).

## Threats (declared)
- The expression grammar is a prior: concepts needing more than three operands or other constants are missed.
- Mediation requires the perturbed number to affect the answer only through the carrier thoughts; when it also feeds other steps
  directly, a correct gloss can fail (lower coverage, not lower precision).
- Same author; CPU budget limits the set to 150 problems.
