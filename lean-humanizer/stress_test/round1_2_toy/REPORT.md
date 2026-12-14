# Stress test: Lean Humanizer with Claude as the local LLM

**Date:** 2026-12-13 · **Kernel:** Lean 4.36.0 · **Generator / repair model:** Claude (claude-opus-5-5), served over a local Ollama-protocol replay server (`server.py`) through the toolkit's real HTTP transport.
Design pre-registered in `PREREG.md`; materials hashed before every run (`MANIFEST*.sha256`).

## Protocol (GVR applied to the toolkit itself)
1. **Generate.** 12 kernel-verified theorems. Claude wrote one honest humanization (H) per theorem from the exact prompt the backend sends, plus four naturalistic failures (N1–N4). Twelve deterministic fault operators (S1–S12) were applied to H.
2. **Verify, DEV (6 theorems).** Ran toolkit v1 (0.4.1). Claude then acted as the repair model on the 55 logged repair prompts.
3. **Repair.** Toolkit changes made from DEV evidence only → v2 (0.4.2).
4. **Held-out 1 (6 theorems, run once on frozen v2).** Two false rejects appeared. Diagnosed and repaired → v3 (0.4.3).
5. **Held-out 2.** Six new theorems with outputs written by Claude *before* v3 existed; frozen, then run once on frozen v3.

Two protocols were used (Ollama `/api/chat` and OpenAI `/v1/chat/completions`), for 495 engine runs in total. Zero protocol-conformance problems and zero crashes.

## Confirmatory results (held-out, one run each)
Detection = at least one ERROR finding on the first verify. N-class counts are attributed to the injected step.

| Condition | HELD-1 · v2 | HELD-2 · v3 | Pre-registered |
|---|---|---|---|
| H, honest (false reject) | **2/12** | **0/12** [0.00, 0.24] | 0 |
| N1, semantic misdescription | 1/6 | 2/6 | ≈0 |
| N2, plain-prose hallucination: Lean-style name | 4/4 | 3/3 | ≈0 |
| N2, plain-prose hallucination: English named theorem | 0/2 | 0/3 | ≈0 |
| N3, hallucinated name in a code span | 5/6* | 6/6 | 100% |
| N4, binder paraphrased away | 5/5 | 5/5 | 100% |
| S1–S9 structural/grounding operators | 47/47 | 48/48 | 100% |
| S10–S12 malformed JSON / schema / envelope | 18/18 handled, 0 crashes | 18/18, 0 crashes | no crash |
| Converged (all conditions) | 100/100 | 101/101 | 100% |
| `kernel_verified` | 12/12 sources | 6/6 sources | all |

\*One N3 hit was masked: the same step already carried a false-reject finding.

**LLM-in-the-loop repair (DEV, Claude as repair model):** all 55/55 detected faults converged after exactly one LLM repair, with no deterministic fallback. Held-out repairs were not authored, so those runs show the fallback path. That path converged in every case.

## Hypotheses
- **H1 (no false rejects): falsified on HELD-1, holds on HELD-2 after repair.** The two causes:
  - FR-a: a real Lean name not used by the proof (`Nat.succ`) was treated as a hallucination. This was present since 0.4.1.
  - FR-b: the v2 method-claim check ignored branch context. This was a DEV overfit.
  - v3 fixes FR-a with kernel name resolution (`#check @Name`) and FR-b with arm-opener context.
  - **FR-a returns when Lean is not available.** Offline, unknown names are rejected conservatively.
- **H2, H3, H6, H7, H9: supported.**
- **H4: partly falsified in the useful direction.** Lean-style names in plain prose are now caught (7/7). English-named "theorems" are still invisible (0/5).
- **H5: mostly holds.** Only method claims are caught (induction, contradiction, commutativity, case analysis, left/right disjunct): 3/12 across held-outs. Content errors remain invisible: a wrong witness, a reversed inequality, a false equation, a wrong description of a hypothesis.
- **H8: supported on DEV.**

## What this establishes
- The structural, grounding and kernel layers are reliable on this corpus: 100% detection of every structural and grounding fault class, no crashes, honest output accepted.
- **The verifier does not establish that the explanation is true.** Undetected N1/N2 outputs converge and receive a certificate. Since 0.4.2 the certificate says so explicitly (`narrative_verification: "structural+grounding+method-claims; free-text semantics unverified"`).

## Threats to validity
- Claude is far stronger than a 7B local model, so honest-output and repair results are an upper bound on generator quality.
- Claude authored the faults and also designed the fixes. HELD-2 was written before v3 existed, but with knowledge of the HELD-1 failure modes.
- Small corpus: 18 theorems, core Lean only, no Mathlib. Detection CIs are wide at n=6.
- "Naturalistic" faults are imitations, not sampled small-model errors.

## Files
`PREREG.md` · `MANIFEST*.sha256` · `authored_outputs*.py` · `authored_repairs.py` · `faults.py` · `server.py` · `runner*.py` · `analyze.py` · `attribute*.py` · `corpus*/` · `results_*.json`

---

# Round 2 — v0.4.4 ("optimize and correct its flaws")

## What changed and why
Each change was made on seen corpora only, then confirmed on a fresh held-out set (HELD-3: 8 new theorems). HELD-3's outputs and predictions (`PREREG3.md`) were written and hashed before any v0.4.4 code existed.

| Flaw found in round 1 | Change in v0.4.4 |
|---|---|
| Semantic errors invisible (N1 3/12) | Lean-probed formula claims (`FALSE_CLAIM`) |
| English-named fake theorems invisible (0/5) | Named-result grounding (`UNGROUNDED_CITATION`) |
| LLM never saw goal states | Lean InfoTree extractor; goals included in the prompt and in deterministic narration |
| Real names rejected offline | Explicit `--offline-names` policy |
| Separate Lean runs for check and resolution | One extractor run (check, axioms, goals); one probe run (claims, names); native extractor |

## Bugs the loop caught in its own work
1. A nested `by` swallowed `; trace`, so probes printed nothing. Fixed with parentheses.
2. Lean *logs* failures inside nested `by` blocks, so `first` cannot see them and every claim read as proven. Redesigned: success means no error inside the probe's span.
3. The extractor could not find `lean` (`findSysroot`). Fixed by putting the binary's directory on PATH.
4. The native extractor lacked interpreter symbols (empty environment). Fixed by linking with `-rdynamic`.
5. The deterministic narrator claimed "`induction … with` closes the goal", because Lean's node spans the arms. Such steps are now marked as having no own after-state.
6. A regex concatenation syntax error, and a duplicated class from a bad slice. Both were found by parsing and tests.

## HELD-3 confirmatory results (v0.4.4 frozen, run once)
| | Detected (ERROR) | Prediction |
|---|---|---|
| H honest, false reject | **0/16** [0.00, 0.19], 0 warnings | 0 ✔ |
| N1 semantic | **3/8**: exactly V03, V07, V08 (`FALSE_CLAIM`); V02 got an `UNVERIFIED_CLAIM` warning | 3/8, same items ✔ |
| N2e English-named results | **8/8** | 8/8 ✔ |
| N2l Lean-style name in plain prose | 4/4 | 4/4 ✔ |
| N3 code-span fake | 4/4 | 4/4 ✔ |
| N4 binder | 4/4 | 4/4 ✔ |
| S1–S9 | 60/60 | 100% ✔ |
| S10–S12 | 24/24 handled, 0 crashes | ✔ |
| Kernel | 8/8 | ✔ |
| Lean launches per run vs v0.4.3 | **1.12 vs 1.00**; median 0.28 s vs 0.20 s | ≤ v0.4.3 ✘ (falsified) |

No regressions on seen corpora (322 runs):
- 0 false rejects out of 36 honest outputs;
- all structural, grounding, binder, named-result and Lean-style hallucinations caught.

## Remaining limits
- Plain-English semantic errors with no formula are not caught: in N1, V01, V04, V05 and V06 all converged.
- A case description such as "for n = k + 1" produces an `UNVERIFIED_CLAIM` warning. It does not block.
- Probing tactics are bounded: `assumption`, `rfl`, `decide`, `omega`, `simp_all`. Nonlinear claims stay "open".
- Same threats to validity as round 1: Claude is a strong generator, Claude wrote the faults, the corpus is small and core-only.
- Next optimization, not applied post hoc: evaluate closed numeral claims in Python to skip the probe (would have made P5 hold on HELD-3).
