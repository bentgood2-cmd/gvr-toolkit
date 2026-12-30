# Round 5: a bug found with the language, fixed in the weights

Round 4's lexicon showed that CODI-GPT2 takes "At a stop 5 people get on" to mean 5 fewer. The same holds for "board", "enter", "climb on" and "hop on"; "join" and
"5 more people get on" are understood. Activation swaps place the wrong meaning on the verb's last token in layers 0-5, moving to the full stop around layers 6-7.

`patch.py` writes a rank-3 change to one matrix (MLP output, layer 3; 12% of its norm) that gives the three verbs the meaning of "join". It is computed in closed form
from activations, with no gradient training, in the style of ROME/MEMIT. The idea of editing weights as a program came from the "Weight-Space Programming" post (rikiyat.github.io);
the emphasis on collateral-damage checks from "Weight space misfolding" (arXiv 2612.17230).

| Prediction (`PREREG_R5.md`) | Before | After | |
|---|---|---|---|
| V1 new phrasings read as adding: under 15%, then at least 80% | 26% | 94.5% | **falsified** (the model already understood some of them) |
| V2 final answers on bus problems, up 30 points | 20.3% (61/300) | 91.0% (273/300) | held |
| V3 verbs not in the patch: under 25%, then at least 50% | 21% | 59% | held, unevenly: "hop on" 97%, "step on" 97% (83% before), "jump on" 41%, "climb on" 2% |
| V4 GSM8K test: under 1 point, under 4% of answers changed | 40.7% (537/1319) | 40.5% (534/1319) | held; 31 answers changed, 2 fixed, 5 broken |
| V5 leaving sentences and other uses of the words | | within 1 point | held |
| V6 random edit of the same size | 26% | 25% | held (no effect) |

Limits: one bug, one model, one frame (a bus). "Climb on" is not fixed. Five GSM8K problems broke.
Run: `python3 try_patch.py`. `r5_smallbatch.py` is the scored script (see `DEVIATIONS_R5.md`). GSM8K files come from openai/grade-school-math and are not included.
