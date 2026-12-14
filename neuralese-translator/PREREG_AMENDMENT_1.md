# Amendment 1 — obfuscated-neuralese condition

Written 2026-12-14 UTC after the confirmatory held-out run of PREREG.md (P1–P9 final, unchanged), and BEFORE any
code for this amendment exists. Reason, from dev evidence: the Coconut model's latents are 100% logit-lens readable,
so translation is at ceiling and the repair stages cannot be tested (P3, P5 falsified by ceiling).

## New system under test
- **M2**: M1 (`results/model.pt`) fine-tuned with the all-latent objective plus an obfuscation penalty that maximises
  the entropy of the logit lens over value tokens at every latent. Stands in for neuralese that drifts out of token space.
  Trained on the same exclusion rule (dev, heldout, heldout2 excluded).
- **Translator additions** (new code, developed on dev only):
  - Generator C: unsupervised clustering of dev step-k latents, each cluster *named by intervention*: substitute the
    centroid into dev items and pick the value whose implied answers it reproduces (≥80% of items), else unnamed.
    Items are glossed by nearest named centroid. Named centroids also serve as prototypes.
  - Causal-only verifier condition: V_sub + V_int (no V_pred). This is the primary condition for this amendment,
    because V_pred relies on exact arithmetic semantics that real neuralese would lack.
- Fresh held-out: `data/heldout2.json`, 1,500 items, seed 20261215, run once on frozen M2 + frozen code.

## Predictions (on correctly answered heldout2 items, M2)
- **A1** M2 accuracy ≥ 90%.
- **A2** Manipulation check: logit-lens top-1 accuracy ≤ 30% at every step.
- **A3** Causal-only GVR precision ≥ 95% (pooled).
- **A4** Causal-only GVR coverage ≥ 50% (pooled) and greater than pooled logit-lens top-1 accuracy.
- **A5** Causal-only verifier: random-fault detection ≥ 80%; clean false-reject ≤ 10%.
- **A6** Regression check on M1 with the new code: precision stays ≥ 95% and coverage ≥ 95%.

If A2 fails, the obfuscation did not work and A3–A5 are reported but not interpreted as a test of repair.
