# Amendment 4 — an arbitrary concept, used arbitrarily

Written 2026-12-14 UTC after Amendment 3's confirmatory run (C1–C6 final), BEFORE any code for this amendment exists.
Motivation: Amendment 3 required the latent's *readout* (how the answer depends on it) to be arithmetic.

## New system under test
- **M5**: same architecture and Coconut curriculum, from scratch, same input tokens.
  v1 = T1[a][b]; v2 = T2[v1][c]; v3 = v2 o3 d (answer). T1, T2 are random 23×23 tables from `random.Random(20261218)`,
  T1 drawn first, row-major, `randrange(23)`. o1 and o2 are ignored. CoT order [v1, v2, v3].
- **Amendment-3 code** (grammar + growth, unchanged) is run first.
- **Interchange readout (repair)**, new code, dev only, blind:
  1. Latents with an arithmetic readout are named by number as in Amendment 3.
  2. A latent k with no arithmetic readout is read *through the next named latent j*: cluster latent k; substitute each centroid into dev items;
     map the resulting latent j to its named value w. Learn, per cluster, w as a function of the smallest input set S' (cross-validated).
  3. Clusters whose learned functions agree are merged into one symbol. Symbols are arbitrary labels.
  4. The symbol's dependency on the inputs defines a symbolic primitive t = Table(S); the learned map G(symbol, S') defines a numeric primitive
     u = G(t, S'), added to the grammar; discovery is re-run. Latent k's readout is F_j(G(z, x_S'), x).
- Translation with the Amendment-1 causal-only machinery using the discovered readouts.
- **Scoring latent 1 up to renaming:** symbols are mapped to true v1 values by majority on dev (fixed before heldout5 is run).
- Fresh held-out: `data/heldout5.json` (seed 20261218), run once. dev = `data/dev.json`.

## Predictions
- **D1** M5 held-out accuracy ≥ 90%.
- **D2** Amendment-3 code leaves latent 1 unexplained, and any vocabulary it does propose is extensionally correct on dev.
- **D3** Interchange naming yields m symbols for latent 1 with 21 ≤ m ≤ 25, and symbol purity w.r.t. true v1 ≥ 95% of dev items.
- **D4** The learned readout table G agrees with the true T2 (under the dev symbol map) on ≥ 95% of the cells it contains.
- **D5** M5 translation on heldout5: precision ≥ 95% (latent 1 under the dev symbol map), coverage ≥ 85%.
- **D6** Regression on M4 (heldout5): the new code adds no extra primitive beyond t; precision ≥ 95%, coverage ≥ 90%.

## Threats (declared)
- An arbitrary concept has no canonical name: "latent 1 holds symbol 7 of Table(a, b)" is identification up to renaming, not meaning.
- The repair needs a downstream latent that is already named. A concept with no named neighbour, or one whose effect is spread over
  several latents, is out of scope.
- Same author for model, method and predictions.
