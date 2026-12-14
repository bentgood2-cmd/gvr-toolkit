# Pre-registration — Tier H: confirm v0.5.3 on fresh theorems and fresh narrations

v0.5.3 was frozen (MANIFEST_H_v053.sha256, 09:54:12 UTC) BEFORE this file was written; the corpus is sampled with a
seed derived from this file. No DEV split: nothing found here is fixed in this tier.

## What changed since Tier G
v0.5.3 checks quoted tactic code under many more tactic heads, checks formulas containing anonymous constructors
(`⟨…⟩`), judges let-bound types without their values, skips `?_` alternatives in the alignment check and records
the toolkit version in snapshots. The new formula and tactic-quote checks could raise false rejects on honest
prose: that is the main risk this tier tests.

## System under test
lean-humanizer v0.5.3 (frozen), Lean 4.36.0, Mathlib v4.36.0, both kernels, oracle snapshot.

## Corpus
Tier C population minus every file sampled in Tiers B–G. Seed = int(sha256(PREREG_H.md)[:8],16). Same strata and
compile filter as Tiers F–G, target 150, all HELD. C2: 12 theorems with 1–5 parsed steps, seeded round-robin over
families.

## Operators
M1–M11 as in Tiers E–G, except M9: a step where the "stale" goal is still one of the goals after the step is not
eligible (on Tiers E–G every M9 miss was such a case; the mutant then names a real remaining goal).

## Authoring rules for C2 (fixed now, before the theorems are known)
- Honest narrations (H), written from the real prompts with Lean's goal states before anything runs on them.
  Each H must, where the proof allows it:
  - quote at least one step's tactic code (verbatim or a verbatim fragment), and
  - state at least one hypothesis type or after-step goal, copying any `⟨…⟩` and `⋯` exactly as Lean prints them.
- One erroneous step per theorem (N), kinds by round-robin in selection order: tactic-quote, formula, hyp, stale,
  closure, other, tactic-quote, formula, hyp, stale, method, other. "tactic-quote" = a quoted tactic with one
  changed detail. "other" = a wrong statement in words only; these are expected misses. A kind that is impossible
  for a proof becomes "other".
- The file is validated (every N entry is a (prose, citations) pair; step ids match the parser) and hashed before
  the run.

## Predictions (HELD, v0.5.3)
P-H1 C1 false reject ≤ 2%; convergence ≥ 97%; Lean kernel 100% of compiled theorems.
P-H2 M2–M8 ≥ 98% each; M1 error ≥ 90%; M9 ≥ 95%; M10 ≥ 95%; M11 ≥ 90%.
P-H3 C2 honest narrations falsely rejected: 0/12.
P-H4 C2 erroneous narrations caught as errors: ≥ 7/12 (the two "other" items are expected misses).
P-H5 Second kernel accepts ≥ 98% of Lean-accepted theorems; offline replay identical on 100%.
P-H6 Median C1 run including the second kernel ≤ 8 s.

## Threats (stated in advance)
- I write the narrations, the errors and the checks; the kind schedule limits, but does not remove, that bias.
- 12 narrations is a small sample (0/12 allows up to 24% at 95% confidence).
- The deployment LLM and the human audit are Tier Q (Colab, GPU), pre-registered separately.
