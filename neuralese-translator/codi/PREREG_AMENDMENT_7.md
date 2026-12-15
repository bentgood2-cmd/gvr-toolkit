# Amendment 7 — a released latent reasoning model (CODI-Llama-3.2-1B): a causal faithfulness audit

Written 2026-12-14 UTC after Amendment 6's confirmatory run (F1–F7 final), BEFORE any code for this amendment's tests exists.

## Disclosed before this pre-registration
- A CPU runner (`codi_model.py`) reproducing zhenyi4/codi `test.py` inference (greedy, 6 latent iterations, projection, no EOS)
  was written and run on GSM8k test problems 0–9 (accuracy check and logit-lens inspection). Those problems are in dev.
- Observation from that inspection: the lens on pre-projection hidden states h0–h6 often reads reference intermediate values,
  frequently in two thoughts (e.g. h1 and h4/h5), with separator-like tokens in h3 and h6.

## Why this round differs from A0–A6
Natural word problems have no exact semantics for "what if this step's result were v′". The only available readout is the problem's
reference solution program (the `<<expr=value>>` steps of GSM8k). Using it means the vocabulary (which step a thought holds) is
proposed from the reference values. So this round does not test translation of unknown content; it tests **causal faithfulness**:
when a thought *appears* to hold a step's value, does the model *use* it the way the program says?

## System under test
- Model: zen-E/CODI-llama3.2-1b-Instruct (MIT), LoRA merged into the included base weights (scale 32/128), bf16, CPU.
  Checkpoint SHA-256 recorded in `codi_ckpt/SHA256`. Fed latents f0…f5 (f_i = prj(h_i)); thoughts h0…h5 are lens-read before projection.
- Data: GSM8k test (openai/gsm8k, parquet SHA-256 recorded). dev = problems 0–299. held-out = 200 problems sampled from 300–1318
  with `random.Random(20261221)` (`splits.json`). Held-out is run once.
- Gloss: (i, j, N) = "thought i holds the result N of reference step j". Proposed when the lens top-1 token of h_i parses as a number
  equal to reference step j's value (if several steps share N, the earliest).
- Donor bank (dev only): fed latents f_i from dev problems, indexed by the lens top-1 number of h_i.
- Readout: re-execute the reference program with step j's result replaced by v′ (later steps use the replaced value wherever the
  original value appears as an operand).
- Tests, on correctly answered problems only:
  - **Single** (primary): V_sub = replace f_i by a donor latent reading N (another dev problem, same index i if available); the answer
    must not change. V_int = replace f_i by donor latents reading 3 alternative values v′ whose program-implied answers differ;
    ≥ 2 of 3 answers must equal the implied answer.
  - **Carriers** (secondary): the same, but every fed latent of this problem whose lens reads N is replaced together.
  - **Fault**: a gloss with a wrong value (a donor-bank value ≠ N whose implied answer differs) must be rejected.

## Predictions (held-out)
- **G1** CODI accuracy on the held-out problems is between 45% and 65%.
- **G2** In ≥ 60% of correctly answered problems, at least one thought's lens reading equals a reference intermediate value.
- **G3** Fewer than half of single-latent glosses pass verification (CODI stores values redundantly, so one latent can be overridden
  by recomputation from the question).
- **G4** The carriers condition passes a larger share of glosses than the single condition.
- **G5** Wrong-value faults are rejected in ≥ 95% of cases (both conditions).
- **G6** Among glosses that pass V_sub, the share passing V_int is below 80% (decodable is not the same as causally used).

## Threats (declared)
- The readout comes from reference solutions written for humans; the model may compute a different but valid path.
- Donor latents may carry problem-specific information beyond the number; a failure can mean "context-dependent encoding" rather
  than "not used".
- CPU budget limits the held-out set to 200 problems; intervals will be wide.
- Same author for method and predictions.
