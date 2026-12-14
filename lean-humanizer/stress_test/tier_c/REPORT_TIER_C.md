# Tier C — fresh Mathlib held-out set for v0.4.8

## Protocol
- `PREREG_C.md` was hashed before any v0.4.8 code existed. Seed: 551860787.
- Population: 90,628 tactic proofs. The harvester was fixed so that `:=` counts only at bracket depth 0, which stops term-mode proofs with auto-param binders from being admitted. All 286 Tier B files were excluded.
- Sample: 341 tried and 313 compiled (8.2% excluded), from 294 files: DEV 78 and HELD 235.

## Development (Tier B HELD and Tier A HELD, now seen; Tier C DEV)
v0.4.8 fixes:
- environment-based axiom audit;
- `<;>` continuation lines;
- `MISSTATED_FORMULA`, the near-miss check, including `⋯`-elided goals; vacuous contexts no longer excuse a misquote;
- position-filtered goal extraction: worst case 209 s → 1.7 s, and DEV mean 6.8 s → 2.2 s.

Each fix has a regression test that fails on v0.4.7.

## Confirmatory HELD (v0.4.8 frozen, 235 theorems, run once)
| Prediction | Observed | |
|---|---|---|
| P-C1 parser exceptions ≤ 5% | 0/235 [0.0, 1.6] | ✔ |
| P-C2 STEP_UNALIGNED ≤ 5% | 0/235 | ✔ |
| P-C3 convergence ≥ 97%; kernel ≥ 99.5% | 100%; 100% | ✔ |
| P-C4 deterministic false reject ≤ 2% | 0/235 [0.0, 1.6] | ✔ |
| P-C5 M2–M8 ≥ 98% each | all 100% (n = 83–235) | ✔ |
| P-C6 M1 error ≥ 40% | 75.9% [65.9, 83.6] (Tier B: 14.6%) | ✔ |
| P-C6 M1 error+warning ≥ 85% | **77.0%** [67.1, 84.6] | ✘ |
| P-C7 median ≤ 3 s | 2.16 s (p95 3.75 s) | ✔ |

## Why P-C6 failed: a soundness bug, diagnosed on this HELD set
For 19 of the 20 missed formula mutants, Lean returned "goal + fact + refuted" for plainly false claims such as `star A * A = 2`. Cause: Mathlib's linters echo the probe *source* (`trace "LHG0:ran"`) in their warnings, and the trace regex matched the echo, so probes that never ran read as run.

Consequences:
- On Mathlib (Tiers B and C), formula-claim verdicts from v0.4.4–v0.4.8 were unreliable in the lenient direction: false claims could pass, but nothing true was rejected.
- Tiers B and C detections came from the textual checks (near-miss, misquote) and from the operators M2–M8.
- Core-Lean tiers were not affected.

Fixed in v0.4.9 (line-anchored traces); confirmed on the fresh Tier D.
