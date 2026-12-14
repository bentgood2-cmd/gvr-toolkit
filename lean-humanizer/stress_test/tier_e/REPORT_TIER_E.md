# Tier E — semantic checks (v0.5.0) on fresh Mathlib theorems

## Protocol
- `PREREG_E.md` was hashed before any v0.5.0 code existed. Seed 2329692372.
- Corpus: the Tier C population minus every file sampled in Tiers B–D. 346 theorems were tried and 307 compiled
  (11.3% excluded), from 295 files: DEV 72 and HELD 235, split by file.
- Narrations for C2 were written by Claude acting as the LLM, from the real prompts with Lean's goal states, and hashed
  (04:07 UTC) before any v0.5.0 code. There are 18 theorems: 6 DEV and 12 HELD. Each has an honest narration (H)
  and one with a planted error (N).
- Three new deterministic operators, as pre-registered, on every theorem:
  - M9 stale goal: the "goal becomes X" names the goal from *before* the step.
  - M10 false closure: "this closes the goal" on a step that leaves goals open.
  - M11 wrong hypothesis type: `h : T'` with another hypothesis's type.
- v0.5.0 was developed on DEV only. It was frozen at 05:18:39 UTC (`MANIFEST_E_v050.sha256`), and HELD was run
  once, on the frozen copy.

## DEV → v0.5.0 (what the DEV evidence changed)
| DEV finding | Fix |
|---|---|
| v0.4.9 misses M9/M10/M11 entirely (0/35, 0/52, 0/30) | `STALE_GOAL`, `CLOSURE_MISMATCH`, `HYP_MISDESCRIBED` |
| N "rewrite 0 back into c n" for a forward `rw` | `DIRECTION_MISMATCH` |
| honest prose: `suffices … by simpa [decode₂_eq_some]` lemma called hallucinated | `suffices T by tac` tail parsed |
| honest prose: "gives a contradiction" when the goal is `False` | grounded by the goal state |
| constructor tags (`| some b`, `with | H α`) demanded as binders | tags are not binders |
| C1 false reject: `[Branch \`x :: l\`]` read as `x : (: l)` | colon must not be part of `::` / `:=` |
| M11 misses: one unparseable probe silenced its neighbours; a shadowed `h`; let-bound types | precise parse-error attribution; introduced names judged after the step; `:= v` stripped |
| Tier A DEV regression: `next h` quoted as code → MISQUOTED_CODE | label shown as before |
DEV after the fixes: C1 false reject 0/72. M1 96.7%, M2–M8 100%, M9 35/35, M10 52/52, M11 30/30. Honest
narrations 0/6 rejected; planted errors caught 5/6. Regressions on the frozen code: Tier A DEV, Tier C DEV and
Tier D DEV + HELD were unchanged, and every unit suite passed.

## Confirmatory HELD (v0.5.0 frozen, 235 theorems, run once)
| Prediction | Observed | |
|---|---|---|
| P-E1 C1 false reject ≤ 2%; convergence ≥ 97%; kernel 100% | 0/235 [0.0, 1.6]; 100%; 100% | ✔ |
| P-E2 M2–M8 ≥ 98%; M1 error ≥ 80% | all 100% (n = 79–235); M1 95.1% [88.1, 98.1] | ✔ |
| P-E3 M9 ≥ 80% | 101/104 = 97.1% [91.9, 99.0] | ✔ |
| P-E4 M10 ≥ 90% | 144/144 = 100% [97.4, 100] | ✔ |
| P-E5 M11 ≥ 80% | 71/71 = 100% [94.9, 100] | ✔ |
| P-E6 honest narrations rejected 0/12 | **2/12** | **✘** |
| P-E7 planted errors caught ≥ 40% (v0.4.9 baseline alongside) | 9/12 as recorded; **8/11** after removing one malformed item; 7/10 also without the rewrite-direction item (v0.4.9: 3/12, i.e. 2/11) | ✔ |
| P-E8 median ≤ 3 s per run | 2.19 s (p95 4.27 s) | ✔ |

**7 of 8 predictions confirmed; P-E6 is falsified.**

### The two false rejects (P-E6)
1. `exists_not_self_orthogonal`, `HYP_MISDESCRIBED`, a bug introduced in v0.5.0. The prose "so now hv : ∃ x,
   ¬v ⬝ᵥ x = 0" was cut at the binder's comma, and a second description in the same sentence also failed to
   parse. Lean reports only the first parse error in a tactic block, so the single retry left one probe un-run.
   That probe was then read as a failed `guard_hyp`. The DEV change "precise parse-error attribution" made this
   possible; the old line-based rule would have stayed silent.
2. `Continuous.exists_contMDiff_approx`, `HALLUCINATED_SYMBOL`, also present in v0.4.9. The prose named
   `exists_contMDiff_approx_and_eqOn`, which the proof calls with dot notation
   (`f_cont.exists_contMDiff_approx_and_eqOn`).

Both are fixed in v0.5.2 (`tests/test_v052.py`, red on 0.5.1). The fix is unconfirmed until a fresh tier
(Tier G) runs.

### Disclosures on P-E7
- **Authoring bug (mine).** For `mapRingHom_star`, the N entry was a bare string instead of a (prose, citations)
  pair. The runner patched in the string's first character. Its "detection" (`EMPTY_PROSE`) therefore does not
  count. The runner now refuses malformed entries.
- **Possible contamination.** `DIRECTION_MISMATCH` was motivated by one DEV item, but it was added with knowledge
  that one HELD N item (`integral_eq_lintegral`) was a direction error. Without that item, 7/10 were caught.
- **Misses** (3): `localizationAway_dimension_zero` (wrong generator count, stated in words),
  `polynomial_ne_zero` (wrong coefficient named in words), and `entourageProd_subset` (components swapped,
  in words). None of them states a formula or a goal, so the verifier cannot see them.

### Mutation misses, for the next DEV round
- M9: `BoundedVariationOn.exists_tendsto_atTop`, `IndepSets.indep`, `prod_erase_of_comm`.
- M1 errors: `subsemigroupMap_surjective` and `UnifIntegrable.unifIntegrable_of_ae_tendsto` (no finding);
  `abs_sub_sin_le` and `zero_le_eval_of_roots_le_of_leadingCoeff_nonneg` (warning only).

## Threats to validity
- The narrations, the planted errors, the operators and the checks all came from one development process (see the
  repository's "How AI was used"), so they are not independent. 12 HELD narrations is a small sample.
- The deployment LLM (qwen2.5-coder:7b) and a human faithfulness audit were not run.
