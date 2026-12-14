# Tier H — confirming v0.5.3 on fresh theorems and fresh narrations

## Protocol
- v0.5.3 was frozen at 09:54:12 UTC. `PREREG_H.md` was hashed at 09:54:30, after that freeze. The corpus was
  sampled from the seed derived from it (148166869).
- Corpus: the Tier C population minus every file in Tiers B–G. 184 theorems tried, 163 compiled, from 155 files;
  all HELD, run once.
- Claude, acting as the LLM, wrote 12 honest narrations (H) and 12 erroneous ones (N) from the real prompts, under the authoring rules and
  kind schedule fixed in the pre-registration. They were hashed at 10:04:51 UTC, before anything ran on them.
- M9 operator change (pre-registered): a step whose "stale" goal is still one of the goals after it is not eligible.

**Disclosed before the run** (in `authored_h.py`): while the `map_S` narration was being written, a likely v0.5.3 bug was noticed.
A binder introduced by an induction arm is judged in the *next* step's context, which can belong to another
branch. The honest narration was written as it would have been anyway, and the frozen code was not changed.

## Results (163 theorems, run once)
| Prediction | Observed | |
|---|---|---|
| P-H1 C1 false reject ≤ 2%; convergence ≥ 97%; Lean kernel 100% | 0/163 [0, 2.3]; 100%; 100% | ✔ |
| P-H2 M2–M8 ≥ 98%; M1 ≥ 90%; M9 ≥ 95%; M10 ≥ 95%; M11 ≥ 90% | 100% each; M1 97.0%; M9 74/74; M10 103/103; M11 58/58 | ✔ |
| P-H3 honest narrations rejected: 0/12 | **1/12** (`map_S`) | **✘** |
| P-H4 erroneous narrations caught ≥ 7/12 | 7/12 [32.0, 80.7] | ✔ (exactly at the bar) |
| P-H5 second kernel ≥ 98%; replay identical 100% | 163/163; 163/163 | ✔ |
| P-H6 median C1 run incl. second kernel ≤ 8 s | 7.09 s (p95 42.8 s) | ✔ |

**5 of 6 predictions confirmed; P-H3 is falsified.**

### The rejected honest narration: `map_S`
Two errors, both on the induction cases:
1. **S4 `HYP_MISDESCRIBED`: the bug disclosed above.** The prose `ih1 : map f (S R (↑n + 1)) = S R' (↑n + 1)` is
   exactly Lean's type for ih1 in the add_two case. v0.5.3 compared it with ih1 in the *next* step, which is the
   neg_add_one case, where ih1 has a different type.
2. **S5 `UNMENTIONED_BINDER`: the narration's fault, by the tool's own rule.** The case `| neg_add_one n ih1 ih2`
   binds n, and the rule says every bound name must be mentioned. The S5 prose never says n. It is a true finding
   under that rule, but it still counts against the prediction, because the narration is faithful.

Fixed in v0.5.4 (`tests/test_v054.py`, red on 0.5.3):
- an arm's binders are judged in the arm's own context;
- a "next step" counts as the after-state only if it continues the same goal (not a sibling bullet or branch).

### Planted errors caught
| Kind | Result |
|---|---|
| tactic-quote ×2 | 2/2 (`MISQUOTED_CODE`): a dropped `←`, and a wrong induction principle name |
| hyp ×2 | 2/2 (`HYP_MISDESCRIBED`) |
| formula ×2 | 1/2: `α.base ≠ β.base` caught (`MISSTATED_FORMULA`); `c ≤ a ⊔ b` (the wrong direction) missed, because Lean could neither prove nor refute it |
| closure | 1/1 |
| method | 1/1 |
| other ×4 (in words only) | 0/4, as expected |

### Other findings, for v0.5.4
Two `STEP_UNALIGNED` warnings (no false reject). The parser split terms that continue on a later line:
- `let f : T :=` followed by a structure literal at the same column;
- a `simp only [… ,` list continued on a shallower line.

Both are fixed in v0.5.4: lines are joined while a bracket is open or a line ends with `:=`.

## Threats to validity
- The narrations, the errors and the checks came from one development process. 12 narrations are a small sample.
- The arm-binder bug was found while the narrations were being written, not by the run. The pre-run disclosure is the only
  evidence that the run did not influence it.
