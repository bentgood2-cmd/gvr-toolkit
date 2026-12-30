# Argot round 1: pre-registration
Written before `extract.py`, `lang.py` or `confirm.py` has been run on any model below. Prior exposure: each model's task accuracy on 3,000
random problems was measured while choosing models, and the repo's published results on them were read.

Development models: M1 (`model`), M3 (`model_tree`). All thresholds were set on these.
Confirmatory models, run once each: M2 `model_obf`, M7 `model_sig`, M8 `model_sigobf`, M4 `model_table`, M5 `model_table2`, M6 `model_table3`.
Read test: 20,000 fresh problems (`results/heldout_argot.json`), excluded from extraction. The models may have seen some in training; the
test is whether the language predicts the model, not whether the model generalises.
Write test: 1,000 random programs per length (3, 6, 12, 24, 48; `*0` left out because it erases earlier errors), 200 branching programs x 23 inputs.

| # | Prediction |
|---|---|
| Q1 | Extraction succeeds on M2, M7, M8 with exactly 23 states |
| Q2 | On M2, M7, M8 the language alone (no network) predicts at least 98% of the model's answers |
| Q3 | Shuffled codes and untrained-model codes each predict under 15% on every confirmatory model |
| Q4 | The extractor abstains on the untrained network |
| Q5 | M4 succeeds with 23 states but no symbolic entry rule (its first step is an arbitrary table), and predicts at least 95% given the first state |
| Q6 | The extractor abstains on M5 and M6, whose steps are different arbitrary tables |
| Q7 | Compiled 48-instruction programs run in one pass at 97% or better on M2, M7, M8 |
| Q8 | At 48 instructions, compiled beats the text chain by at least 1 point on at least two of M2, M7, M8 |
| Q9 | Branching programs reach at least 97% on M2, M7, M8 |
| Q10 | When M2, M7, M8 answer wrongly, the language gives the model's wrong answer in under 30% of cases (it captures the rule, not the slips) |
| Q11 | The invented primitives generate exactly 529 functions on M2, M7, M8 (all maps x -> ax+b mod 23) |

Kill rule: if Q2 or Q3 fails, the "language" claim is withdrawn.
