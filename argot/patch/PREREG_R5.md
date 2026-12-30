# Argot round 5: find a bug with the language, fix it in the weights. Pre-registration
Bug (found by round 4's lexicon): CODI-GPT2 takes people boarding a bus as people leaving. Patch: `patch.py`, layer 3, scale 1, fitted on 40 problems with "get on", "board",
"enter" and the understood sentence "join". No gradients. Settings were chosen on GSM8K *train* problems and the phrases in `p1.py`-`p3.py`.
Test, run once: new number pairs (seed 7001), phrasings and controls in `r5.py` that have not been run on the model, all 1,319 GSM8K test problems.
| # | Prediction |
|---|---|
| V1 | Before the patch, new phrasings with the three verbs are read as adding in under 15% of cases; after, at least 80% |
| V2 | Final answers on three-sentence bus problems with those verbs rise by at least 30 points |
| V3 | Verbs not in the patch ("climb", "hop", "step", "jump" on): at least 50% after, from under 25% |
| V4 | GSM8K test accuracy changes by less than 1 point, and under 4% of answers change |
| V5 | Leaving sentences, and other uses of the same words, change by less than 5 points on average |
| V6 | A random edit of the same size to the same matrix fixes under 10% |
