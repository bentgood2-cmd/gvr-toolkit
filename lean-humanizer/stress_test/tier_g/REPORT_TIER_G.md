# Tier G — confirming v0.5.2 on fresh theorems and fresh narrations

## Protocol
- v0.5.2 was frozen at 06:44:50 UTC. `PREREG_G.md` was written and hashed after that, at 06:45:09. The corpus was
  sampled with a seed derived from it (1554452664), so the sample cannot have shaped the code.
- Corpus: the Tier C population minus every file in Tiers B–F. 178 theorems tried, 162 compiled, from 158 files;
  all HELD, run once.
- C2: 12 theorems picked round-robin over families. Claude, acting as the LLM, wrote an honest narration (H) and one erroneous step (N) for
  each, from the real prompts with Lean's goal states. The kinds followed the schedule fixed in the
  pre-registration, with "other" where a kind was impossible for that proof. The file was validated and hashed
  (06:54:57 UTC) before anything ran on it.

## Results (162 theorems, run once)
| Prediction | Observed | |
|---|---|---|
| P-G1 C1 false reject ≤ 2%; convergence ≥ 97%; Lean kernel 100% | 0/162 [0, 2.3]; 100%; 100% | ✔ |
| P-G2 M2–M8 ≥ 98%; M1 ≥ 80%; M9 ≥ 80%; M10 ≥ 90%; M11 ≥ 80% | 100% each; M1 96.7%; M9 97.4%; M10 100%; M11 100% | ✔ |
| P-G3 honest narrations rejected: 0/12 | 0/12 [0, 24.3] | ✔ |
| P-G4 erroneous narrations caught ≥ 6/12 | 6/12 [25.4, 74.6] | ✔ (exactly at the bar) |
| P-G5 second kernel accepts ≥ 98%; replay identical 100% | 162/162; 162/162 | ✔ |
| P-G6 median C1 run incl. second kernel ≤ 8 s | 7.60 s (mean 13.5 s, p95 45 s); second kernel alone 4.9 s | ✔ (close) |

**All six predictions confirmed.** The two causes of Tier E's falsified P-E6 did not recur on fresh honest
narrations. Each of those narrations included at least one hypothesis description or after-step goal, so the new
checks were actually exercised.

### Which planted errors were caught
| Kind | Caught by | Result |
|---|---|---|
| hyp ×2 | `HYP_MISDESCRIBED` | 2/2 |
| stale | `STALE_GOAL` | 1/1 |
| closure | `CLOSURE_MISMATCH` | 1/1 |
| method | `METHOD_MISMATCH` | 1/1 |
| formula ×2 | `MISSTATED_FORMULA` (`a 1 = 1` for `a 0 = 1`) | 1/2; `RingHom.ker f = ⊤` was a warning only: Lean could neither prove nor refute it |
| other ×5 (wrong object or wrong reason, in words) | — | 0/5, as expected |

Every targeted kind was caught except one formula that Lean could not decide. Errors stated only in words (for
example "x is in xs" for "x is in ys", or "trace form" for "Killing form") pass. This is the documented limit.

### Cost
With the second kernel on, a C1 run is 3.5× slower: median 7.6 s against about 2.2 s for Lean alone. The tail is
heavy (p95 45 s) because large dependency closures take nanoda a long time to check. Use `--second-kernel off`
when speed matters more than the independent re-check.

## Threats to validity
- The narrations, the errors and the checks came from one development process; the fixed kind schedule limits, but
  does not remove, that bias.
- 12 narrations: 0/12 false rejects still allows up to 24% at 95% confidence.
- The deployment LLM (qwen2.5-coder:7b) and a human faithfulness audit are still not measured.
