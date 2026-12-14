# Pre-registration — Tier D: fresh Mathlib held-out set for v0.4.9

Written, and the corpus sampled and hashed, BEFORE v0.4.9 is frozen. v0.4.9's only change over v0.4.8
(line-anchored probe traces, found on Tier C HELD) was made before this file was written; Tiers A–C are seen.

## System under test
lean-humanizer v0.4.9 (frozen before the HELD run), Lean 4.36.0, Mathlib v4.36.0 (fc4f59e), default policies.

## Corpus
Population = the Tier C population (`harvest_c.py`, depth-aware `:= by`), minus every file sampled in
Tiers B or C (file-disjoint). Seed = int(sha256(PREREG_D.md)[:8],16). Strata length × family; target 300,
floor 5, ≤ 3× attempts per cell; standalone compile with `lake env lean`. Files split 30% DEV / 70% HELD.

## Conditions
C1 deterministic narrator; C3 mutation operators M1–M8 (unchanged `runner_b.py`).

## Predictions (HELD, v0.4.9)
P-D1 parser exceptions ≤ 5%.            P-D2 theorems with STEP_UNALIGNED ≤ 5%.
P-D3 convergence ≥ 97%; kernel_verified ≥ 99.5%.
P-D4 C1 false reject ≤ 2% (now that probes really run on Mathlib, honest goal notes must still pass).
P-D5 M2–M8 ≥ 98% each.                  P-D6 M1 ERROR ≥ 80% and ERROR+WARN ≥ 85%.
P-D7 median wall time per C1 run ≤ 3 s.
HELD run exactly once.
