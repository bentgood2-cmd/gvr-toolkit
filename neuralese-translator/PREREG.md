# Pre-registration — GVR neuralese translator, toy latent reasoner

Author: Brett Goodwin (Archon Systems Division). Written 2026-12-14 UTC, before any translator run on the trained model.

## System under test
1. **Latent reasoner** (the thing being translated): 4-layer, d=128, tied-embedding GPT trained from scratch with a Coconut curriculum
   (facebookresearch/coconut design: latent thought = last-layer hidden state of previous position, fed back as next input embedding;
   stage k replaces the first k CoT steps with k latents; optimizer reset per stage). Final model reasons with 3 latents, no text.
   Task: `((a o1 b) o2 c) o3 d mod 23`, ops ∈ {+,−,×}. Intermediates v1, v2, v3 are the gold "meaning" of the latents.
   Checkpoint: `results/model.pt` (hash in MANIFEST).
2. **GVR translator** (`harness/translator.py`): gloss language "After step k, the running value is v."
   - Generate: logit lens top-k on latent h_k (modelled on CODI `probe_latent_token.py`).
   - Verify (no gold access): V_sub substitution of a re-encoded gloss (dev prototype latent) must leave the model's answer unchanged;
     V_pred the gloss's arithmetic meaning + visible operands must predict the model's answer;
     V_int step-role intervention: substituting 3 other values' prototypes must move the answer as the gloss semantics predicts (≥2/3).
   - Repair: R1 top-2/3 lens candidates; R3 prototypes rebuilt from verified glosses only; R2 logistic probe trained on verified glosses (pseudo-labels, no gold); else abstain.
   - Gold intermediates are read only by `harness/score.py`.

## Corpus and split
- Problems sampled with published seed 20261214 (`harness/make_splits.py`): dev = 1,500, held-out = 1,500, disjoint, and both excluded from training.
- Items are independent random tuples, so the split is by item.
- Dev: used to build prototypes and the probe, and to fix bugs. Held-out: run **once**, on frozen code and model, using dev-built state.

## Conditions
- Full GVR (G+R1+R3+R2, verifier = sub+pred+int); no-repair (G only); unverified logit-lens top-1 baseline.
- Verifier ablations on faults: sub_only, pred_only, sub+int, full.
- Necessity ablations: all latents replaced by the dev mean latent; all latents zeroed.

## Fault classes (verifier test; applied to the gold gloss of every step of every correctly answered held-out item)
- clean (gold value; measures false reject); off_by_one (v±1); random (uniform ≠ v); step_swap (value of the next step, applicable only when it differs).
- Malformed glosses (step/value out of range, wrong types): outcome must be "no crash, rejected".
- A fault whose implied answer equals the gold's is counted and reported as *behaviourally identical* (undetectable in principle by behaviour).

## Metrics
Translation metrics are on correctly answered held-out items (the latent's meaning is ambiguous when the model is wrong; wrong items reported as exploratory).
- Model accuracy; ablation accuracy.
- Per step: logit-lens top-1 accuracy vs gold; coverage (glosses accepted); precision (accepted gloss == gold).
- Verifier detection per fault class; clean false-reject.
- Swap test: replace latent h_k with another item's real latent that received the same accepted gloss; rate the answer is unchanged
  (measures information the gloss omits).
- Counts with Wilson 95% intervals.

## Predictions
- **P1** Model held-out accuracy ≥ 90%.
- **P2** Mean-latent ablation lowers accuracy by ≥ 30 points (latents are necessary).
- **P3** For every step, full-GVR precision > unverified logit-lens top-1 accuracy.
- **P4** Full-GVR precision ≥ 95% (all steps pooled).
- **P5** Repair raises coverage above no-repair coverage (pooled) while precision stays ≥ 95%.
- **P6** Full verifier detects ≥ 90% of each fault class; clean false-reject ≤ 10%.
- **P7** sub_only verifier (purely causal, no arithmetic semantics) detects ≥ 80% of random faults.
- **P8** Swap test preserves the answer in ≥ 95% of pairs (glosses are near-complete for this toy).
- **P9** Malformed glosses: 0 crashes, all rejected.

## Threats to validity (declared in advance)
- All code, faults and fixes written by the same author/agent; faults are synthetic.
- V_pred uses the gloss language's arithmetic semantics. In this toy that semantics is exact, so V_pred alone is near-sufficient; real neuralese
  has no such exact semantics. The causal-only verifier (sub_only, P7) is the transferable result.
- Toy model (~0.8M params), single task, single modulus. Gold is exact here, unlike real models. Results do not transfer to frontier models without re-testing.
