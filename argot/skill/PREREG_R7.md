# Argot rounds 7 and 8. Pre-registration
## Round 7: programs installed as words (`r7.py 7101 80 r7.json full 1`, CODI-GPT2, one run)
Eight new random programs (five that compile to one sentence, two to two sentences, one "double, then add k") are compiled by Argot and written into one matrix (layer 1) under
made-up words. Development used seed 1. Scores: final answers on new problems, all 1,319 GSM8K test problems.
| # | Prediction |
|---|---|
| X1 | Before: each word gives the program's result in under 10% of problems |
| X2 | After: mean over the eight at least 90% when the word comes first, at least 85% after another step |
| X3 | At least 7 of 8 skills reach 85% when the word comes first |
| X4 | Problems using two of the five short skills: at least 85% right |
| X5 | "dance", "handstand", "magic trick" run no program in more than 5% of cases |
| X6 | GSM8K test accuracy falls by at most 1 point (many answers may change; 16% did in development) |
## Round 8: thoughts as values (`h1.py 8101 600 h1.json`, saved languages from rounds 4 and 4b, one run)
| # | Prediction |
|---|---|
| Y1 | A thought translated by Argot beats the raw thought by at least 15 points, in both directions |
| Y2 | Raw thoughts still work far above the wrong-number control (at least 15 points above), in both directions |
| Y3 | CODI keeps at least 85% of its undamaged accuracy with noise as long as the thought itself |
| Y4 | Blends: at a quarter of the way, the first value wins and the second is under 5%; at three quarters, the reverse, in both models |
