# Tier D — fresh Mathlib held-out set for v0.4.9

## Protocol
- `PREREG_D.md` and the corpus were hashed before v0.4.9 was frozen. Seed: 590935477.
- Same population as Tier C, minus all 580 files sampled in Tiers B and C.
- Sample: 335 tried and 312 compiled (6.9% excluded), from 292 files: DEV 85 and HELD 227.
- DEV showed no defect, so v0.4.9 was frozen unchanged.

## Confirmatory HELD (v0.4.9 frozen, 227 theorems, run once)
| Prediction | Observed | |
|---|---|---|
| P-D1 parser exceptions ≤ 5% | 0/227 [0.0, 1.7] | ✔ |
| P-D2 STEP_UNALIGNED ≤ 5% | 1/227 = 0.4% | ✔ |
| P-D3 convergence ≥ 97%; kernel ≥ 99.5% | 100%; 100% | ✔ |
| P-D4 deterministic false reject ≤ 2% | 0/227 [0.0, 1.7] | ✔ |
| P-D5 M2–M8 ≥ 98% each | all 100% (n = 84–227 per operator) | ✔ |
| P-D6 M1 error ≥ 80%; error+warning ≥ 85% | 93.8% [87.0, 97.1]; 95.8% [89.8, 98.4] | ✔ |
| P-D7 median ≤ 3 s per run | 2.09 s (p95 3.08 s; 1.04 Lean launches per run) | ✔ |

**All seven predictions were confirmed.** This is the first tier with no falsified prediction.
