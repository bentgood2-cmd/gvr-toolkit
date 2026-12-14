# Tier A — real theorems from Lean 4.36.0 core (Init, Std)

## Protocol
Pre-registered in `PREREG_A.md` (seed 1990151333, from its hash). The inputs were frozen in `MANIFEST_A.sha256`, and the toolkit was frozen as v0.4.5 (`MANIFEST_v5.sha256`) before the HELD run.

- **Population:** 22,954 tactic-proof theorems in 507 files.
- **Sample:** stratified by length × tactic family × source. 708 were tried and 557 compiled standalone; the 21.3% excluded (private helpers, local macros, context) are listed per stratum in `funnel.json`.
- **Split by file:** DEV has 80 theorems and HELD 477, from 179 files in total.
- **Generators:**
  - the deterministic narrator on every theorem;
  - 24 honest narrations written by Claude from the real prompts with Lean goal states;
  - 8 mutation operators.

## The GVR loop on DEV (v0.4.4 → v0.4.5)
| Metric on DEV (80) | v0.4.4 | v0.4.5 |
|---|---|---|
| Deterministic narrations wrongly rejected | 27 (34%) | **0** |
| Converged | 66% | **100%** |
| Formula mutants (M1) given an error or warning | 60% | **96.7%** |
| Renamed-lemma mutants (M2) detected | 86% (masked by false rejects) | **100%** |

The fixes are F1–F7 in `CHANGELOG.md`. Each has a regression test that failed on the previous version. F7 is a **soundness** fix: a probe that throws aborted the rest of the tactic block, so later false claims read as proven. It was present since v0.4.4.

## Confirmatory HELD (v0.4.5 frozen, 477 theorems, run once)
| Prediction | Observed | |
|---|---|---|
| P-A1 parser exceptions ≤ 10% | 0/477 [0.0, 0.8] | ✔ |
| P-A2 STEP_UNALIGNED ≤ 10% | 13/477 = 2.7% | ✔ |
| P-A3 convergence ≥ 95%; kernel 100% | 98.1%; **476/477** | ✔ / ✘ |
| P-A4 deterministic false reject ≤ 5% | 9/477 = 1.9% [1.0, 3.5] | ✔ |
| P-A5 honest Claude narrations 0/16 rejected | **2/16** | ✘ |
| P-A6 M2–M8 ≥ 95% | M2 99.7%; M3–M8 100% (n = 127–477 each) | ✔ |
| P-A7 M1: error ≤ 30%, error+warning ≥ 80%, strict ≥ 80% | 19.4% / 89.4% / 88.8% | ✔ |
| P-A8 median ≤ 1.0 s/run | 0.36 s | ✔ |

## Why the falsified predictions failed (diagnosed on HELD → v0.4.6)
- **Kernel 476/477:** not a bad proof. The file has `open Classical`, so `#print axioms` printed `choice`, and the audit rejected it. Fixed with `pp.fullNames`.
- **Honest narrations 2/16:**
  - citing `BitVec.not_lt` was rejected because the proof uses `BitVec.not_lt.mp`;
  - "the list lemmas" matched the named-result pattern.
- **9 deterministic false rejects:**
  - binders the parser did not model (`fun`, `rename_i`, alternative-only match arms);
  - a `?` inside an identifier.

## v0.4.6 on the now-seen HELD (exploratory only)
- Deterministic false rejects: 1/477 (0.2%).
- Kernel: 477/477.
- Honest narrations rejected: 0/16.
- M2: 100%.
- These are *not* confirmatory: the fixes were made using this set. **Tier B (Mathlib, `PREREG_B.md`) is the fresh held-out set for v0.4.6.**

## Known limits
- Formula mutants of *goal statements* mostly reach warning, not error (19% error), because a misstated goal is usually neither provable nor refutable. `--claims strict` makes them blocking.
- `<;>`-leading continuation lines are still parsed as separate steps. Seen on HELD only, so they are deferred by protocol.
- Threats to validity:
  - Claude wrote the honest narrations, the mutation operators and the fixes;
  - Claude is stronger than the deployment model, and Tier B measures qwen2.5-coder:7b;
  - the theorems are core-library lemmas, which skew towards automation one-liners.
