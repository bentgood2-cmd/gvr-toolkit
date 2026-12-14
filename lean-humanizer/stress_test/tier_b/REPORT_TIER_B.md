# Tier B — real Mathlib theorems (Mathlib v4.36.0, commit fc4f59e)

Run in the Claude workspace after `cache.mathlib.org` was allowlisted. 9,117 prebuilt cache files were fetched;
`lake exe cache get` read only `https://cache.mathlib.org` (confirmed in `Cache/Infra.lean:121`).

## Protocol
- `PREREG_B.md` was hashed before any run; the deviation is recorded in `DEVIATIONS_B.md`.
- Seed: 2396215752.
- **Population:** 89,575 tactic-proof theorems in 6,720 Mathlib files.
- **Sample:** 340 tried and 313 compiled standalone (7.9% excluded), from 286 files: DEV 89 and HELD 224, split by file.
- **Deviation:** the qwen2.5-coder:7b condition (P-B6) and the human audit (P-B7) were not run. There is no GPU here, and Ollama's hosts are not allowlisted. Use `lean_humanizer_tierB_mathlib.ipynb` for those.

## GVR on DEV
v0.4.6 frozen on DEV results:
- 0/89 false rejects;
- 100% convergence and kernel-verified;
- every structural and grounding mutant caught.

One defect was found: an **auto-param default** in a signature, `(hi : i < n := by lia)`, was taken for the start of the proof. On term-mode theorems the narrator then "verified" signature fragments. This is fixed in v0.4.7: `:=` counts only at bracket depth 0, with a red/green test. The same fix also corrected a silent mis-narration on Tier A (`toList_ric`).

## Confirmatory HELD (v0.4.7 frozen, 224 theorems, run once)
| Prediction | Observed | |
|---|---|---|
| P-B1 parser exceptions ≤ 10% | 1/224 = 0.4% (a term-mode refusal) | ✔ |
| P-B2 STEP_UNALIGNED ≤ 10% | 1/223 = 0.4% | ✔ |
| P-B3 convergence ≥ 95%; kernel ≥ 99% | 99.6%; 222/223 = 99.6% | ✔ |
| P-B4 deterministic false reject ≤ 5% | 1/223 = 0.4% [0.1, 2.5] | ✔ |
| P-B5 M2–M8 ≥ 95% | all 100% (n = 81–223 per operator) | ✔ |
| P-B5 M1 error+warning ≥ 80% | **78.0%** [67.9, 85.6] | ✘ (narrow) |
| P-B6 / P-B7 (real 7B model, human audit) | not run (deviation) | — |
| P-B8 median ≤ 5 s per run | 2.09 s (p95 3.62 s; 1.04 Lean launches per run) | ✔ |

## Exploratory diagnosis (for v0.4.8; needs a fresh held-out set)
- **The single false reject is a checker bug, not a bad proof.** The axiom audit queried a wrongly qualified theorem name (regex namespace resolution). Fix: take declared names from Lean's environment in the extractor.
- **18/82 formula mutants drew neither error nor warning.** Lean elides proof terms as `⋯` in printed goals, so those formulas cannot be re-parsed and probed. Fix: flag quoted formulas that nearly match a printed hypothesis or goal but differ.

## Across tiers (confirmatory runs only)
| | Core Lean HELD (v0.4.5, n = 477) | Mathlib HELD (v0.4.7, n = 224) |
|---|---|---|
| Deterministic false reject | 1.9% | 0.4% |
| Convergence | 98.1% | 99.6% |
| M2–M8 detection | 99.7–100% | 100% |
| M1 error+warning | 89.4% | 78.0% |
| Median time per run | 0.36 s | 2.09 s |
