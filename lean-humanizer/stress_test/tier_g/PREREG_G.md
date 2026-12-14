# Pre-registration — Tier G: confirm v0.5.2 on fresh theorems

v0.5.2 was frozen (MANIFEST_G_v052.sha256, 06:44:50 UTC) BEFORE this file was written; the corpus is sampled with a
seed derived from this file, so it cannot have influenced the code. There is no DEV split: nothing found here is fixed
in this tier.

## Why
Tier E falsified P-E6: 2 of my 12 honest narrations were rejected. v0.5.2 fixes both causes (probe retries, unquoted
hypothesis text, dot-notation lemma names). Those fixes were made on Tier E HELD, which is therefore spent. This tier
asks whether the fix holds on narrations and theorems nobody has seen.

## System under test
lean-humanizer v0.5.2 (frozen), Lean 4.36.0, Mathlib v4.36.0, both kernels (Lean + nanoda_bin), oracle snapshot.

## Corpus
Tier C population minus every file sampled in Tiers B–F. Seed = int(sha256(PREREG_G.md)[:8],16). Same strata and
compile filter as Tier F, target 150, all HELD.
C2 selection: 12 theorems with 1–5 parsed steps, seeded round-robin over families (as in Tier E).

## Authoring rules for C2 (fixed now, before the theorems are known)
- I write each honest narration (H) from the real prompt with Lean's goal states, as an LLM would, before running
  anything on it. Every H must contain at least one statement the new checks judge, where the proof allows it:
  a hypothesis described with its type (`h : T` or unquoted), or a goal stated after a step ("the goal becomes …").
- I write one erroneous narration (N) per theorem, changing one step, in a kind fixed now by round-robin over the
  12 items in selection order: hyp, stale, closure, formula, method, other, hyp, stale, closure, formula, direction,
  other. "other" = a plausible wrong statement no check targets (e.g. a wrong count or wrong object), so it should
  usually be missed. Where a kind is impossible for a proof (e.g. no rewrite for "direction"), I use "other".
- The file is validated (every N entry is a (prose, citations) pair; step ids match the parser) and hashed before
  the run.

## Predictions (HELD, v0.5.2)
P-G1 C1 false reject ≤ 2%; convergence ≥ 97%; Lean kernel 100% of compiled theorems.
P-G2 M2–M8 ≥ 98% each; M1 error ≥ 80%; M9 ≥ 80%; M10 ≥ 90%; M11 ≥ 80%.
P-G3 C2 honest narrations falsely rejected: 0/12.
P-G4 C2 erroneous narrations caught as errors: ≥ 6/12 (the two "other" items are expected misses).
P-G5 Second kernel accepts ≥ 98% of Lean-accepted theorems; offline replay identical on 100%.
P-G6 Median C1 run including the second kernel ≤ 8 s.

## Threats (stated in advance)
- I write the narrations, the errors and the checks. Knowing the checks biases which errors I think of; the fixed
  kind schedule and the two "other" slots limit this, but do not remove it.
- 12 narrations is a small sample: 0/12 has a Wilson upper bound of 24%.
- Not tested here: the deployment LLM (qwen2.5-coder:7b) and a human faithfulness audit (deferred to the end).
