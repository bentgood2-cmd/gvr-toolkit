# Argot round 6: the automatic find-and-fix loop. Pre-registration
`loop.py` was developed on CODI-GPT2 with the bus and pond scenes (`scenes.DEV`). Test: four scenes neither model has been run on (`scenes.TEST`: room, cars, books, coins; 50 sentences),
both models, seed 6101, one run each. The loop sees only the A wordings. Scoring uses the B wordings (other lead-ins and nouns) and all 1,319 GSM8K test problems.
"Right" = the thought after the sentence holds the number a person would expect. "Misread" = right in under half of cases. Settings are the same for both models.

| # | Prediction |
|---|---|
| W1 | At least 5 misread sentences are found in each model |
| W2 | The loop fixes at least 60% of them on CODI and 40% on Coconut ("already fixed by an earlier patch" counts) |
| W3 | On held-out wordings, fixed sentences rise by at least 25 points on average |
| W4 | On held-out wordings, sentences that were understood before lose at most 3 points on average |
| W5 | GSM8K test accuracy falls by at most 1 point |
| W6 | Verification matters: at least one patch that fixed its target is rejected for the damage it did, in each model |
