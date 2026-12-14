# Pre-registration — Tier E: semantic claims on real Mathlib theorems (toolkit v0.5.0)

Written, the corpus sampled, and Claude's narrations authored and hashed BEFORE any v0.5.0 code exists.
Tiers A–D are seen (development data). Qwen-coder is deferred to the end by the user's instruction.

## System under test
lean-humanizer v0.5.0 (to be frozen before HELD), Lean 4.36.0, Mathlib v4.36.0, default policies.

## Corpus
Tier C population minus all files sampled in Tiers B, C, D. Seed = int(sha256(PREREG_E.md)[:8],16).
Strata length × family; target 300, floor 5; standalone compile with `lake env lean`; 30% DEV / 70% HELD by file.

## Conditions
C1 deterministic narrator on every theorem.
C3 mutation operators M1–M8 (unchanged) plus three semantic operators (deterministic, use Lean's goal states):
  M9  stale goal: a "`X`" stated as the step's result (after "becomes", "into", "leaving", "now") is replaced
      by the target Lean shows BEFORE the step (applies where before ≠ after and neither contains `⋯`).
  M10 false closure: a step that does not close a goal (goals after ≥ goals before) is narrated as
      "This closes the current goal." (replacing any "The goal becomes …" sentence).
  M11 hypothesis misdescription: for a step that introduces a hypothesis h whose type Lean prints, append
      "Here h : `T'`." where T' is the printed type of a different hypothesis in the same context.
C2 Claude-as-LLM on 18 theorems (6 DEV, 12 HELD; 1–5 parsed steps; seeded round-robin over families):
  H  honest narration from the real prompt with goal states;
  N  one naturalistic semantic error per theorem (correct names; wrong account of what a step does),
     authored together with H before v0.5.0 exists.

## Predictions (HELD, v0.5.0)
P-E1 C1 false reject ≤ 2%; convergence ≥ 97%; kernel 100%.
P-E2 M1–M8 unchanged from Tier D within noise: M2–M8 ≥ 98%, M1 ERROR ≥ 80%.
P-E3 M9 ERROR ≥ 80%.   P-E4 M10 ERROR ≥ 90%.   P-E5 M11 ERROR ≥ 80%.
P-E6 C2 honest false reject 0/12.
P-E7 C2 naturalistic semantic errors: ERROR detection ≥ 40% (v0.4.9 baseline on the same items reported
     alongside, computed on the frozen v0.4.9).
P-E8 median wall time per C1 run ≤ 3 s.
