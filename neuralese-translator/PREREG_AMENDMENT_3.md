# Amendment 3 — a concept outside the grammar

Written 2026-12-14 UTC after Amendment 2's confirmatory run (B1–B6 final), BEFORE any code for this amendment exists.
Motivation: Amendment 2's grammar contained the true intermediates by construction. Here the model's first step is an
arbitrary lookup table, so no expression in the grammar describes any of its latents.

## New system under test
- **M4**: same architecture and Coconut curriculum, from scratch. Input tokens unchanged (`a o1 b o2 c o3 d`).
  v1 = T[a][b] with T a fixed random 23×23 table (Python `random.Random(20261217)`, row-major, `randrange(23)`); o1 is ignored.
  v2 = v1 o2 c; v3 = v2 o3 d (answer). CoT order [v1, v2, v3].
- **Grammar discovery** (Amendment 2 code, unchanged) is run first. It should report all three latents unexplained.
- **Vocabulary growth (repair)**, new code, dev only, blind (inputs, latents and model answers only):
  1. Readout first: for an unexplained latent, rank readouts F (expressions in z and the inputs) by how consistently each latent cluster
     admits one value v with F(v, x) = model answer; then name cluster centroids by intervention under the best F and verify by intervention.
  2. Dependency: find the smallest set S of input positions on which the named value is a deterministic function
     (split-half cross-validated lookup accuracy ≥ 95%, with ≥ 30% of held-back tuples seen).
  3. If no grammar expression over S matches, define a new primitive t = Table(S) learned from dev (majority value per S-tuple),
     add t to the grammar as a leaf, and re-run grammar discovery on the remaining unexplained latents. Repeat until no progress.
- Translation then uses the Amendment-1 causal-only machinery with the discovered readouts.
- Fresh held-out: `data/heldout4.json` (seed 20261217), run once. dev = `data/dev.json`.

## Predictions
- **C1** M4 held-out accuracy ≥ 90%.
- **C2** Grammar-only discovery (Amendment 2 code) on M4 dev marks all 3 latents unexplained (no false vocabulary).
- **C3** Vocabulary growth finds latent 1 depends on exactly S = {a, b} (not o1), and the learned table agrees with the true T on ≥ 95% of
  the (a, b) cells that appear in dev.
- **C4** After adding t, grammar discovery recovers latent 2 = t o2 c and latent 3 = (t o2 c) o3 d (extensionally on dev).
- **C5** M4 translation on heldout4 with the grown vocabulary: precision ≥ 95% (against the training CoT), coverage ≥ 90%.
- **C6** Regression: the new discovery code on M2 and M3 (heldout4) still recovers their Amendment-2 vocabularies and adds no new primitive.

## Threats (declared)
- The readout grammar for F (how the answer depends on the latent) is still arithmetic over the inputs. A concept whose *use* is also
  arbitrary would need the same extensional treatment for F, which this amendment does not attempt.
- A learned table is an extensional definition. It is a faithful description of the concept, not an explanation of it.
- Same author for model, method, predictions.
