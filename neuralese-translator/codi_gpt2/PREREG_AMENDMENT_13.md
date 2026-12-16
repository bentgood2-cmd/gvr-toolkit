# Amendment 13 — transfer to a second released model: CODI-GPT2

Written 2026-12-15 UTC after Amendment 12's confirmatory run (M1–M7 final), BEFORE any translator output on CODI-GPT2 has been seen.

## Disclosed before this pre-registration
- Checkpoint `zen-E/CODI-gpt2` (sha256 fd223b14…d8417), GPT-2 config and tokenizer from `openai-community/gpt2`.
- LoRA merged as in CODI's `scripts/test_gpt2.sh` (r 128, alpha 32, targets c_attn/c_proj/c_fc; Conv1D, so the delta is (B·A)ᵀ);
  projection 768 with LayerNorm; 6 latents; remove_eos (`codi_gpt2/merge_gpt2.py`, `codi_gpt2/codi_gpt2_model.py`).
- Fidelity: greedy accuracy on GSM8k test dev problems 0–299 is 131/300 = 43.67% (paper: 43.7%). Lens readings were inspected
  only to confirm they parse (290/300 problems have a numeric reading); no translator was run on CODI-GPT2.

## System under test
The frozen A11 translator (`audit11.py`, hash in `MANIFEST_A11.sha256`) and the frozen A12 route judge (`route.py`,
`route_score.py`, `analyze_a12.py` logic), unchanged. `codi_gpt2_model.py` is installed as `codi_model` before import
(`gpt2_shim.py`); no audit file is edited. A dev run on CODI-GPT2 (dev problems 0–299) is allowed only to check that the pipeline
runs; any change it forces is recorded as a deviation before the held-out run.

## Data
400 held-out problems from GSM8k test 300–1318, `random.Random(20261227)` (`splits_a13.json`), run once. These problems include
the Llama rounds' held-out sets; none has been run through CODI-GPT2.

## Predictions (held-out, values from the Llama rounds A10–A12)
- **N1** ≥ 95% of Tier R gloss units identified (Llama A11/A12: 100%).
- **N2** Testable constant decoys fail Tier R in ≥ 97% of cases (Llama: 100%).
- **N3** Concept precision of scorable Tier C glosses ≥ 90% (Llama: 81.4–100%).
- **N4** Tier C glosses on ≥ 25% of correctly answered problems (Llama: 40–47%; a smaller model, so set lower).
- **N5** Reference misses are route-valid more often than the control: one-sided exact binomial test against the control's rate,
  p < 0.01, with ≥ 5 misses (retest of M2).
- **N6** ≥ 80% of reference misses are route-valid.
- **N7** The control's route-valid rate is ≤ 35%.

## Threats (declared)
- The translator and judge were designed on CODI-Llama; GPT-2's lens tokens (BPE) and alternating readable positions may suit
  them worse (lower coverage), which this round measures rather than fixes.
- Same author; same GSM8k test set as the Llama rounds (but a different model).
