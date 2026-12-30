# Argot round 4: two released models, version 4. Pre-registration
Models: Coconut-GPT2 (`ModalityDance/latent-tts-coconut`) and CODI-GPT2 (`zen-E/CODI-gpt2`): same base network, different training. Both were used in development
(extraction seeds 21, 22; test seeds 31-33, 41-44; wordings `frames.DEV`). Confirmation uses extraction seed 9101, test seed 9102 and wordings `frames.CONFIRM`,
which neither model has been run on. One run per model. Scale .6: 900 problems, 540 in new wordings, 120 programs per length. "Right" means true arithmetic,
known only to `score.py`. The chain baseline is run at 1, 2 and 3 steps per problem and gets credit for its best.

| # | Prediction |
|---|---|
| U1 | Registers found unaided: Coconut thought 2 then 5; CODI thought 1 then 3 and 5 |
| U2 | The extracted language gets at least 95% of problems right, for both models |
| U3 | It beats the model it came from by at least 25 points on Coconut and at least 2 on CODI |
| U4 | Scrambled language under 5% right |
| U5 | Refused: shuffled thoughts of either model, and GPT-2 before latent training |
| U6 | Learned sentence meanings match the model's thoughts on fresh cases at least 90% (CODI) and 80% (Coconut) |
| U7 | For each model, at least one sentence is given a meaning that is wrong for a person but right for the model (at least 70% on fresh cases) |
| U8 | One new instruction from 3 examples: at least 95% (CODI), 80% (Coconut); 5 examples no worse than 1 by more than 2 points |
| U9 | Compiled 32-step programs: at least 90% (CODI), 80% (Coconut), and at least 15 points above the best chain |
| U10 | Under 3 word problems on average at 32 steps, both models |
| U11 | New wordings, Coconut: language at least 10 points more accurate than the model |
| U12 | When the model is wrong, the language gives the same wrong answer under 5% of the time |

Kill rule: if U4 fails, or a shuffled control is accepted, the claim is withdrawn for that model.
