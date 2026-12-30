# Argot round 3: a released model (CODI-GPT2). Pre-registration
Development used extraction seed 11 and test seeds 77, 501-503. The confirmatory run uses new seeds throughout: extraction 9001 (new bank, probes and
contexts) and test problems 9002. It is run once. Same model as development: this confirms the method on fresh data, not on another model.
Scope: starting values 1-60, + and - by 2-20, * by 2-4, up to three operations, intermediate values 1-60. Read test: 1,005 problems in each of the
extraction wording and two wordings never used for extraction. Write test: 201 random programs of +/- 2-9 at each length 4, 8, 16, 32.

| # | Prediction |
|---|---|
| T1 | 60 to 95 states found, at least 95% of them with a distinct printed name |
| T2 | Self-repair ("algebra") at least halves wrong + missing cells |
| T3 | At most 5 primitives, which spell at least 36 of the 41 instructions |
| T4 | Language alone predicts the model's answer on at least 90% (extraction wording) |
| T5 | ... and at least 80% (new wordings) |
| T6 | The scrambled table predicts under 5% |
| T7 | The extractor refuses shuffled thoughts, and refuses the network before CODI training |
| T8 | Compiled 32-step programs at least 93% correct, and at least 8 points above the text chain |
| T9 | Compiled 32-step programs use under 2 word problems on average; the text chain uses 11 |
| T10 | Whole programs written as one word problem: under 10% correct at 8 steps and above |
| T11 | From one example of a new instruction (+/- 21-30), the language matches the model on at least 95% of other states |
| T12 | Thought-to-thought execution, one instruction per pass, falls below 20% by 16 steps (a predicted failure) |
| T13 | When the model is wrong, the language gives the same wrong answer under 10% of the time |

Kill rule: if T4 or T6 fails, or T7's shuffled control is accepted, the claim of a language for this model is withdrawn.
