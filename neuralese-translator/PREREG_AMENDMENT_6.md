# Amendment 6 — a chain of arbitrary steps

Written 2026-12-14 UTC after Amendment 5's confirmatory run (E1–E5 final), BEFORE any code for this amendment exists.
Motivation: Amendment 4 reads an arbitrary latent only through a later latent that has a *numeric* name. In a chain of arbitrary steps,
only the answer has one.

## New system under test
- **M6**: same architecture and Coconut curriculum, from scratch, same input tokens.
  v1 = T1[a][b]; v2 = T2[v1][c]; v3 = T3[v2][d] (answer). T1, T2, T3: random 23×23 tables from `random.Random(20261220)`, drawn in that order,
  row-major, `randrange(23)`. All operator tokens are ignored. CoT order [v1, v2, v3].
- **Amendment-4 code** (grow2, unchanged) is run first.
- **Recursive interchange (repair)**, new code, dev only, blind:
  1. Backward pass, last latent to first: a latent with no arithmetic readout is read through the next latent, whether that latent is named by
     number or by symbol; its readout is the next latent's readout composed with the learned table G(z, x_S').
  2. Forward pass: each symbol's dependency set is searched over the input positions plus the symbols already defined for earlier latents.
- Translation: Amendment-1 machinery with the Amendment-5 transplant verifier (sub + int-when-informative + trans).
- Symbols are mapped to true values by majority on dev for scoring, fixed before heldout7 is run.
- Fresh held-out `data/heldout7.json` (seed 20261220), run once. dev = `data/dev.json`.

## Predictions
- **F1** M6 held-out accuracy ≥ 90%.
- **F2** Amendment-4 code leaves latents 1 and 2 unexplained on M6 dev and proposes nothing false.
- **F3** Recursive interchange reads latent 2 through latent 3 (S' = {d}) and latent 1 through latent 2 (S' = {c}); both have 21–25 symbols
  with purity ≥ 95%.
- **F4** Dependencies: latent-1 symbol = Table(a, b); latent-2 symbol = Table(s1, c), where s1 is latent 1's symbol.
- **F5** The learned readout tables match T2 and T3 (under the dev symbol maps) on ≥ 95% of their cells.
- **F6** M6 translation on heldout7: precision ≥ 99% and coverage ≥ 90% on every latent.
- **F7** Regression on M5 (heldout7): precision ≥ 99%, coverage ≥ 95%.

## Threats (declared)
- Errors compound backward: latent 1's readout goes through two learned tables.
- Same author for model, method and predictions; toy model; symbols identified only up to renaming.
