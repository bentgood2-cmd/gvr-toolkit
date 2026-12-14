# Pre-registration — Tier C: fresh Mathlib held-out set for v0.4.8

Written, and the corpus sampled and hashed, BEFORE any v0.4.8 code exists. Tiers A and B are fully seen
and are now development data.

## System under test
lean-humanizer v0.4.8 (to be frozen before the HELD run) with Lean 4.36.0 and Mathlib v4.36.0 (fc4f59e).
Default policies (claims=warn, offline-names=error).

## Corpus
`harvest_c.py` = the Tier B harvester with one population fix: a theorem is included only if its first
`:=` at bracket depth 0 is followed by `by` (Tier B's harvester admitted term-mode proofs whose signature
contains an auto-param `(h : p := by tac)`). Theorems from the 286 files sampled in Tier B are excluded
(file-disjoint). Seed = int(sha256(PREREG_C.md)[:8],16). Strata length × family; target 300, floor 5,
≤ 3× attempts per cell; standalone compile with `lake env lean`. Files split 30% DEV / 70% HELD.

## Conditions
C1 deterministic narrator; C3 mutation operators M1–M8 exactly as Tiers A/B (same `runner_b.py` operators).

## Predictions (HELD, v0.4.8)
P-C1 parser exceptions ≤ 5%.            P-C2 theorems with STEP_UNALIGNED ≤ 5%.
P-C3 convergence ≥ 97%; kernel_verified ≥ 99.5% of parsed theorems.
P-C4 C1 false reject ≤ 2%.               P-C5 M2–M8 detection ≥ 98% each.
P-C6 M1 ERROR+WARN ≥ 85% and M1 ERROR ≥ 40%.
P-C7 median wall time per C1 run ≤ 3 s.
Toolkit changes only from DEV (Tier C DEV and Tiers A/B, all seen). HELD run exactly once.
