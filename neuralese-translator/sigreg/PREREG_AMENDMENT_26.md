# Amendment 26 — Isotropic thoughts: a SIGReg stress test

Written 2026-12-22 UTC after Amendment 25, before either model below has been run on `data/heldout8.json`.

## Question
LeJEPA's SIGReg (Balestriero & LeCun 2025, arXiv:2511.08544) pushes a batch of embeddings toward an isotropic Gaussian by testing
random 1-D projections against N(0, 1). Trained on a latent reasoner's thoughts, it removes the clustered geometry that logit lenses,
probes and prototypes exploit. The translator never reads geometry: it verifies a gloss by what the model does under substitution,
intervention and transplant. Prediction: thoughts made isotropic (and, with A1's pressure, unreadable by the lens) are still translated
as well as before. A second question, settled on development data and tested here: does isotropy hide the values from a linear probe?

## Models (trained on development settings, then frozen)
- **M7** = M1 fine-tuned with loss CE + 0.3 · mean over the three latents of the Epps–Pulley statistic (256 random directions,
  t ∈ [0, 3], 17 nodes), ramped over 1,000 of 3,000 steps (`train_sig.py`, seed 1). `results/model_sig.pt`.
- **M8** = M2 (A1's lens-obfuscated M1) fine-tuned with the same SIGReg term plus A1's obfuscation term (weight 1.0), seed 2.
  `results/model_sigobf.pt`.
SIGReg is implemented from the paper's definition (`sigreg.py`); the reference code is CC BY-NC 4.0 and was read, not copied.
One configuration per model was trained; no other was tried. Training excluded dev, heldout–heldout7 and heldout8.

## System (frozen)
The A6 scorer and translator, unchanged (`harness/score6.py`: grammar discovery, growth, recursive interchange, transplant verifier),
task `chain`; dev states `results/a6_dev_state_m7.pkl`, `_m8.pkl`. Geometric readability (`readability.py`): logit-lens top-1;
multinomial logistic-regression probe and nearest class mean, fit on dev latents, scored on the split; Epps–Pulley statistic of the
raw latents (same random directions for every model, seed 0).

## Data
`data/heldout8.json`: 1,500 fresh chain problems (`random.Random(20270108)`, excluding dev and heldout–heldout7). Run once.

## Development (`a26_dev_results.json`; translator on dev, readability fit on dev and scored on heldout)
Epps–Pulley (Gaussian reference ≈ 1.0): M1 422.5/363.7/150.9, M7 6.25/5.97/6.75; M2 1053/1136/1200, M8 5.37/5.73/6.11.
Lens top-1: M7 1.0/0.9993/0.9907, M8 0/0/0.0007. Probe: M7 1.0/0.9993/0.9973, M8 1.0/1.0/0.9987.
Translator (dev): M7 coverage 4,472/4,494, precision 4,472/4,472, false rejects 35/4,494; M8 4,492/4,494, 4,492/4,492, 2/4,494;
random and off-by-one glosses rejected 4,494/4,494 for both. Discovery selected exactly the true chain expression at every latent for both (the A6 scorer fixes the vocabulary on dev and
does not re-run discovery on held-out data, so this is reported as a development result, not a prediction).

## Predictions (heldout8)
- **SG1** Isotropy: the Epps–Pulley statistic of M7's latents is ≤ 0.1 × M1's, and M8's ≤ 0.1 × M2's, at every latent.
- **SG2** Lens: M8's top-1 ≤ 1% and M7's ≥ 95% at every latent (SIGReg alone does not hide the lens).
- **SG3** Isotropy does not hide the values: a linear probe fit on dev reads ≥ 95% at every latent of M7 and M8.
- **SG4** Model accuracy ≥ 95% (M7, M8).
- **SG5** Translation precision ≥ 99.5% (M7, M8).
- **SG6** Translation coverage ≥ 95% (M7, M8).
- **SG7** Random and off-by-one wrong glosses rejected ≥ 99% (M7, M8).
- **SG8** Correct glosses rejected ≤ 2% (M7, M8).

## Threats (declared)
- Toy models (~0.8 M parameters) on a 3-step modular chain; SIGReg was added by fine-tuning, not from scratch.
- SIGReg tests random 1-D projections; structure confined to a few dimensions is diluted in most of them, so "isotropic" here means
  "passes SIGReg's test far better than before" (statistic within a factor of about 6 of Gaussian samples), not exactly Gaussian.
- Same author built the models and the translator.
