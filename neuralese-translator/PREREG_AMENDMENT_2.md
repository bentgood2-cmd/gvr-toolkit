# Amendment 2 — discovering the vocabulary

Written 2026-12-14 UTC after Amendment 1's confirmatory run (A1–A6 final), BEFORE any code for this amendment exists.
Motivation: Amendments 0–1 handed the translator its vocabulary ("running value after step k") and the latent-to-step
alignment. Real neuralese offers neither.

## New system under test
- **M3**: new latent reasoner, same architecture and Coconut curriculum, trained from scratch on the same token inputs
  `a o1 b o2 c o3 d` but with a hidden tree semantics: answer = (a o1 b) o2 (c o3 d) mod 23, CoT order [c o3 d, a o1 b, answer].
  A translator that assumes the left-to-right chain is wrong for M3 on latents 1 and 2.
- **Vocabulary discovery** (blind; told only the input tokens and the model's own answers):
  - Hypothesis space: every expression tree over the input numbers (n1..n4, each at most once, in any order) with internal nodes
    using the problem's operator slots (o1..o3, each at most once); semantically identical hypotheses merged by their values on dev.
  - Generate: for latent k, rank hypotheses E by normalised mutual information between E(x) and k-means clusters of the latents.
  - Verify: for each top E, find a readout F (an expression using a placeholder z for the latent plus the remaining inputs) that agrees with the
    model's own answers on dev; then intervene: substitute cluster centroids named E = v', and the answer must equal F(v', x).
  - Accept the (E, F) with the highest intervention success, if it is ≥ 90%; otherwise the latent is "unexplained".
  - Then translate with the Amendment-1 causal-only machinery, using F in place of the hand-given chain semantics.
- Data: dev = data/dev.json (development); fresh held-out = data/heldout3.json (seed 20261216), run once.
- Models tested blind: M2 (chain, obfuscated) and M3 (tree, lens-readable).

## Predictions
- **B1** M3 held-out accuracy ≥ 90%.
- **B2** The Amendment-1 translator (hand-given chain vocabulary) on M3: coverage ≤ 20% on latents 1 and 2, and precision ≥ 95%
  (it does not invent wrong translations).
- **B3** Discovery on M3 dev recovers latent 1 = c o3 d, latent 2 = a o1 b, latent 3 = full answer (extensionally, on dev).
- **B4** Discovery on M2 dev recovers latent 1 = a o1 b, latent 2 = (a o1 b) o2 c, latent 3 = answer.
- **B5** M3, discovered vocabulary, causal-only GVR on heldout3: precision ≥ 95% (scored against the training CoT), coverage ≥ 90%.
- **B6** Same for M2: precision ≥ 95%, coverage ≥ 90%.

## Threats (declared)
- The grammar (expressions over the inputs with their own operators) still encodes a prior: it contains the true intermediates by construction.
  Real neuralese may hold concepts outside any grammar we write.
- Same author for model, grammar, hypotheses and predictions.
