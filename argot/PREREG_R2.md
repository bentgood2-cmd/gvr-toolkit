# Argot round 2: pre-registration
Round 1 falsified Q1, Q2 (as a consequence of refusal), Q5 and the write predictions: the extractor refused all four models it should have
read. Cause (development evidence): it grouped thoughts by geometry (k-means); clusters mixed values or produced phantom states. Repair:
states are defined only by the answers a thought causes. All round-1 models are now development data; on them the repaired extractor reads
M1, M2, M7, M8, M4 and refuses M3, M5, M6.

Confirmatory models, trained from new seeds for this round, on which no extraction code has been run when this is frozen:
- F1: arithmetic chain, thoughts pushed towards isotropy with SIGReg (the condition that broke round 1).
- F2: '*' replaced by an operator with no human name, x -> S[x] + y with S a random permutation.
Held-out problems: 20,000, new, excluded from training and extraction (`results/heldout_r2.json`). Each model is scored once.
Applicability: a model below 90% task accuracy is reported but not interpreted; its accuracy is seen in the training log.

| # | Prediction |
|---|---|
| S1 | Extraction succeeds with exactly 23 states on F1 and F2 |
| S2 | The language alone predicts at least 98% of the model's answers on F1 and F2 |
| S3 | Shuffled codes and untrained-model codes predict under 15% on both |
| S4 | The untrained network is refused |
| S5 | F1's primitives generate exactly 529 functions; F2's generate more than 20,000 (capped search) |
| S6 | On F2 at least one invented primitive gets no human label |
| S7 | F1: compiled 48-instruction programs at least 97% correct, in 1 pass each |
| S8 | F2: compiled 48-instruction programs at least 90% correct, but using more passes than the 16 of the text chain |
| S9 | Branching programs at least 95% correct on F1 and F2 |
| S10 | On problems the model gets wrong, the language gives the model's wrong answer under 30% of the time (pooled) |
| S11 | The round-1 extractor refuses F1 |

Kill rule: if S2 or S3 fails, the "language" claim is withdrawn.
Not claimed: anything about models that reason over open-ended content. A state here is one of a small finite set.
