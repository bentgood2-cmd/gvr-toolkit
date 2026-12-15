# Amendment 8 — why do single-thought swaps fail on CODI? Twin interchange

Written 2026-12-15 UTC after Amendment 7's confirmatory run (G1–G9 final), BEFORE any code for this amendment exists.

## Question
In A7, swapping one CODI thought for a donor latent (from another problem) that reads a different value almost never moved the
answer to the program-implied value (13/987), and swapping every thought showing the value did so for 9.12% of glosses. Two
explanations predict different outcomes:
- **Context-dependent encoding (H-ctx):** donor latents carry their own problem's context, so a latent from a *minimally different
  twin of the same problem* should succeed where a foreign donor failed.
- **Bypass (H-byp):** the answer is recomputed from the question tokens (still in the cache), so even twin latents will not move it as
  the program predicts.

## System under test
- CODI-Llama-3.2-1B, runner and merged weights as frozen in Amendment 7 (hashes in `MANIFEST_A7.sha256`).
- **Twin:** change one number in the question that is an operand of reference step 0 (first standalone occurrence in the text) by the
  first delta in (+1, +2, +3, −1, +4, +5, −2, +10) for which the re-executed program stays positive and integer at every step. The twin is
  used only if CODI answers it with the twin program's answer.
- Glosses as in A7: thought i of the base problem reads base step j's value v (lens top-1 before projection).
- Patches into the base run (base question in the cache), all on correctly answered base problems with a valid twin:
  - **T-all:** all six fed latents from the twin.
  - **T-carriers:** the fed latents of every base thought reading v, taken from the twin at the same positions.
  - **T-single:** one thought's fed latent from the twin.
  - **D-carriers (paired control):** the same thoughts, filled with foreign donors (A7 dev bank) reading the twin's step-j value v′.
- Implied answer for a gloss = base program with step j set to v′ (twin's step-j value).
- Data: 150 held-out problems sampled from GSM8k test indices not used in A7 (dev 0–299 and A7 held-out excluded) with
  `random.Random(20261222)` (`splits_a8.json`), run once. Development on dev problems.

## Predictions (held-out)
- **H1** T-all: the patched answer equals the twin's answer on ≥ 50% of twin pairs (the thoughts mediate the change).
- **H2** T-carriers reaches the implied answer more often than D-carriers on the same glosses (paired; supports H-ctx).
- **H3** T-single reaches the implied answer less often than T-carriers.
- **H4** Among T-all patches that change the answer, ≥ 70% change it to exactly the twin's answer.
- **H5** At least 90% of attempted base problems that CODI answers correctly yield a valid twin that CODI also answers correctly.

## Threats (declared)
- Twins change one surface number; CODI may answer some twins by a different path. Only correctly answered twins are used.
- The reference program decides which step a number feeds; GSM8k annotations are sometimes loose.
- Same author for method and predictions; CPU budget limits the set to 150 problems.
