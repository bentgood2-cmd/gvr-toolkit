# Pre-registration — Tier B: real Mathlib theorems + real local LLM (fresh held-out for v0.4.6)

Written and hashed before any Mathlib run. Tier A HELD was used to diagnose v0.4.6, so it is no longer
confirmatory; this tier is the fresh held-out set for v0.4.6.

## System under test
lean-humanizer v0.4.6 (frozen; MANIFEST in the package) with Lean 4.36.0 and Mathlib tag v4.36.0
(prebuilt cache from cache.mathlib.org). Default policies (claims=warn, offline-names=error).

## Corpus and sampling
`harvest_b.py` with LH_ROOT=<mathlib4>, LH_TOPS=Mathlib: every `theorem`/`lemma` with a `:= by` proof
(same exclusions as Tier A). Strata: length × dominant tactic family. Seed = int(sha256(PREREG_B.md)[:8],16).
Files split 30% DEV / 70% HELD. Target 300 compiling theorems, floor 5 per cell, ≤3× attempts per cell.
Standalone file: `import <own module>` + scope skeleton + renamed theorem; compiled with `lake env lean`.
Exclusion funnel reported per stratum.

## Conditions
C1 deterministic narrator on all sampled theorems; C3 mutation operators M1–M8 (as Tier A);
C2-LLM: qwen2.5-coder:7b (Ollama, temperature 0.1) on a seeded sample of 60 HELD theorems, through the
full GVR loop (fallback_after=2). Its first outputs are also mutated (C3 on C2).
Human audit: the blind CSV (no verifier verdicts) of first LLM outputs is labelled per step
faithful Y/N by two annotators independently; Cohen's κ reported; disagreements adjudicated.

## Predictions (HELD)
P-B1 parser exceptions ≤ 10%.            P-B2 theorems with STEP_UNALIGNED ≤ 10%.
P-B3 convergence ≥ 95%; kernel_verified ≥ 99% of parsed theorems.
P-B4 C1 false reject ≤ 5%.               P-B5 M2–M8 detection ≥ 95%; M1 ERROR+WARN ≥ 80%.
P-B6 qwen2.5-coder:7b: verifier rejects ≥ 20% of first outputs; ≥ 90% converge (incl. fallback).
P-B7 Human audit: among steps the verifier accepted, annotators judge ≤ 20% unfaithful; κ ≥ 0.6
     (if κ < 0.6 the audit is reported as unreliable, not used for claims).
P-B8 Median wall time per C1 engine run ≤ 5 s (Mathlib imports).
Toolkit changes only from DEV; HELD run once.
