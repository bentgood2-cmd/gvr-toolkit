# Tier Q report: the deployment model through the loop (machine half)

**System under test.** lean-humanizer v0.5.4, frozen, with narrator qwen2.5-coder 7B. Run setup:
- Weights: Qwen's official Q4_K_M GGUF.
- Server: Ollama v0.40.25's own llama-server build, behind an /api/chat front end (AMENDMENT_Q2).
- Lean 4.36.0, Mathlib v4.36.0.
- Corpus: 60 fresh Mathlib theorems.

**Run.** 2026-12-21, 03:46–21:53 UTC, in nine chunks. Every chunk first checked every manifest, the toolkit and the model hash; all matched every time.
- Two chunks were cut short when the workspace environment shut down.
- The two theorems in progress each time were rerun from the start under the rule fixed in advance (`INTERRUPTIONS.md`).
- Their four discarded model calls are left out of every figure below.

**Predictions decided here.**

| Prediction | Threshold | Observed | |
|---|---|---|---|
| P-Q1 no engine crash; an unusable answer always falls back safely | 0/60 | 0/60 [0.0, 6.0] | ✔ |
| P-Q2 the loop certifies the model's own text | ≥ 50 % | 22/60 = 36.7 % [25.6, 49.3] | ✘ |
| P-Q3, P-Q4, P-Q5 | human ratings | `audit_blind.csv`, 154 items, sent to raters | open |

## What happened, theorem by theorem

| Outcome | Theorems |
|---|---|
| First answer certified as written | 21 |
| Certified after a model repair | 1 |
| Model's repairs failed; the rule-based narrator took over and was certified | 38 |
| Not converged | 0 |
| Engine crash or parse error | 0 |

- **First answers.**
  - Every first answer was usable: valid JSON with the right steps (60/60 [94.0, 100]).
  - The verifier accepted 21/60 as written (35.0 % [24.2, 47.6]).
  - Every final narration was kernel-verified (60/60).
- **Repair was the weak point.**
  - Of the 39 first answers that needed repair, the model fixed one: 1/39 = 2.6 % [0.5, 13.2].
  - Across all 77 repair answers, 76 drew exactly the same finding codes as the answer before them. The findings, each with a hint, did not change the model's text.
  - Each of the 38 failures used the full allowance of two model repairs before the deterministic narrator took over.
- **By proof shape.**
  - The model's own text was certified for 9/22 one-step proofs, 12/24 two- to three-step proofs, 0/10 four- to seven-step proofs and 1/4 longer ones.
  - Rewriting proofs fared worst: 1/12, against 7/12 for decision-procedure proofs.

**Why first answers were rejected.** Counted in theorems; one theorem can have several codes.

| Check | Theorems | What the model did |
|---|---|---|
| `TACTIC_MISMATCH` | 15 | Filled the `tactic` field with something other than the tactic: a prose sentence (12 segments), `rewrite` for `rw` (10), or `introduce` for `intro` (1). It was the only error in 14 theorems. |
| `UNMENTIONED_BINDER` | 15 | Did not name a hypothesis the step introduces (`hsc`, `hp_top`, …) |
| `UNGROUNDED_CITATION` | 8 | Named a result the step does not use ("the AEStronglyMeasurable property of the indicator function" on a `simp` step) |
| `UNGROUNDED_RHETORIC` | 6 | Wrote "trivially true" |
| `HALLUCINATED_SYMBOL` | 3 | Listed lemmas the proof never uses as `cited_symbols` (`Set.Finite.induction_on`, `Quotient.inductionOn`). Both exist in Lean or Mathlib, but a segment may only cite names from its own proof |

Twelve first answers also drew `UNVERIFIED_CLAIM` warnings: formulas Lean could neither prove nor refute with the probe tactics. No formula claim was refuted or misstated.

**Is the verifier too strict here?** It is too early to say. At least one citation finding looks like a false positive: "the indicator₀ theorem" on a step that does use `AEStronglyMeasurable.indicator₀`. The `rewrite`/`rw` mismatches are a field-format rule, not a content error. The human ratings will decide whether a flagged step was really unfaithful (P-Q4). The verifier passed 96 first-answer steps, and the ratings will also measure how many of those were unfaithful, i.e. the verifier's misses (P-Q5). Nothing has been changed in response, and nothing will be until the ratings are in.

## Cost

| Measure | Value |
|---|---|
| Model calls | 137: 21 theorems took 1 call, 1 took 2, 38 took 3 |
| Prompt length | median 812 tokens, max 3,631. No prompt reached the 4,096-token context, so context shift never truncated one. |
| Answer length | median 209 tokens, max 596. Every answer ended with a normal stop. |
| Time per model call | median 84 s, max 422 s (2 CPU cores) |
| Time per theorem | median 275 s, max 1,160 s; total 6.0 h of narration and verification |

## Threats specific to this run
- The runtime is Ollama's own llama.cpp server with Ollama's launch flags and request body, but not Ollama's Go front end (AMENDMENT_Q2). The prompt template and sampling settings match Ollama's. Ollama's own scheduler and caching are not reproduced.
- The weights are Qwen's GGUF at the same quantization as the Ollama library tag, not the library file itself.
- Sampling at temperature 0.1 is unseeded, so a rerun can differ. The two interrupted theorems were fresh draws (`INTERRUPTIONS.md`).
- One model at one quantization and one temperature.

## For the raters (P-Q3 to P-Q5)
1. Give each rater **only** `audit_blind.csv`.
   - It has 154 items, shuffled: 108 from first answers only, 45 that are in both a first answer and a certified narration, and 1 from a certified narration only.
   - Each row shows the Lean step, the goal before it, and the prose.
   - Do not share `audit_key.json`, `held_Q.json`, the snapshots or this report before rating. All of them are in the repository, which can reveal the verifier's verdicts, so ask the raters not to open `stress_test/tier_q/` until they have finished. This blinding rests on the raters' word.
2. Each rater fills the `faithful_Y_N` column independently: `Y` if the prose correctly describes what the step does, `N` otherwise. Save the files as `ratings_A.csv` and `ratings_B.csv`.
3. Run `python3 -I kappa_q.py ratings_A.csv ratings_B.csv audit_key.json` for P-Q3 to P-Q5 and Cohen's kappa.

## Files
- `held_Q.json`: per-theorem results.
- `shim_requests.jsonl`: every model call.
- `snapshots/`: oracle snapshots, one per theorem.
- `audit_blind.csv` and `audit_key.json`: rating items, and the key to them.
- `INTERRUPTIONS.md`, `RUN_STARTED_UTC.txt`.
- `report_q.py`: descriptive breakdown, written during the run; it decides no prediction.
- `papers/lean-humanizer/compute_results.py`: recomputes every number above from `held_Q.json`.
