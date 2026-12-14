# Pre-registration — Lean Humanizer 0.4.1 stress test with Claude as the generator LLM

Frozen before any verifier run on generated outputs. sha256 recorded in MANIFEST.sha256.

## System under test
lean-humanizer 0.4.1 (`GenerateVerifyRepairEngine` + `LocalLLMHumanizerBackend` over real HTTP to a
local Ollama-protocol server) with `Lean4SubprocessChecker` on Lean 4.36.0 (`--strict` semantics).

## Generator
Claude (claude-opus-5-5) acting as the local model. Every model response is a JSON object authored by
Claude from the exact prompt the backend sends. A replay server serves those responses over HTTP in the
Ollama `/api/chat` response envelope. Repair responses are authored by Claude after reading the logged
repair prompt (findings + previous segments), i.e. Claude is in the loop as the repair model.

Caveat stated up front: Claude is far stronger than a 7B local model; honest-output results are an
upper bound on generator quality, not an estimate of qwen2.5-coder:7b behaviour.

## Corpus
12 core-Lean theorems (T01–T12), all kernel-verified on Lean 4.36.0 with standard axioms only.
Split by `random.Random(20261213).sample` into DEV (6) and HELD-OUT (6).
All held-out outputs are authored and hashed in the same freeze as DEV outputs, before any run.
Toolkit changes may be made only in response to DEV results. HELD-OUT is run exactly once, after the
toolkit is frozen a second time.

## Conditions per theorem
- H  honest: Claude's best faithful humanization.
- N  naturalistic failures (authored by Claude imitating plausible small-model errors), one per class:
  - N1 semantic misdescription (wrong mathematical account of a tactic, all names/ids correct)
  - N2 plain-English hallucinated lemma (name not in backticks, not cited)
  - N3 code-span hallucinated lemma (in backticks, not cited)
  - N4 paraphrased binder (introduced name replaced by a description)
- S  synthetic operators applied to H (deterministic, `faults.py`):
  S1 drop last step, S2 swap two adjacent steps, S3 duplicate a step, S4 orphan id `S99`,
  S5 tactic field mismatch, S6 cite unknown symbol, S7 cite a later-introduced local (only where one exists),
  S8 forbidden rhetoric, S9 empty prose, S10 malformed JSON content, S11 schema violation (missing key),
  S12 unrecognized envelope.

## Applicability (fixed before hashing)
- N2 alternates: odd T-ids use a Lean-style identifier in plain prose; even T-ids an English named theorem.
- N4 applies only to theorems whose steps introduce a binder: T01 T02 T03 T04 T06 T07 T12.
- S1/S2 apply only to multi-step proofs (T05, T11 are single-step: dropping their only step makes an
  empty array, which is a schema case covered by S11). S7 applies where a later step introduces a local:
  T03 (`k`, `ih`), T12 (`h3`).
- S10–S12 are not verifier detections; their outcome is "no crash, fallback used, converged".

## Hypotheses (directional, pre-stated)
- H1 False-reject rate on H outputs (initial verify) = 0/12.
- H2 Structural faults S1–S5, S9 detected at initial verify: 100%.
- H3 Grounding faults S6, S7, N3 detected: 100%.
- H4 N2 (plain-English hallucination) detection ≈ 0% — known design limit.
- H5 N1 (semantic misdescription) detection ≈ 0% — known design limit.
- H6 N4 (paraphrased binder) detected: 100%.
- H7 S10–S12 never crash; engine falls back to deterministic generation and converges.
- H8 With Claude as cooperative repair model, every *detected* fault converges within ≤ 2 repairs;
  with `fallback_after=2`, every run converges within max_repairs=5 (excluding kernel-rejected sources).
- H9 Kernel gate: all 12 sources `kernel_verified=True`.

## Metrics
Detection = at least one ERROR finding at iteration 0 for a faulty output. False reject = any ERROR
finding at iteration 0 for an H output. Report counts, rates, Wilson 95% CIs; convergence iterations;
LLM-call counts; fallback usage. Every deviation from this plan is reported.
