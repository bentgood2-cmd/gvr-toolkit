# Round 14: a bug report on a model's rules
Argot learns the championship Othello-GPT's own rules (as in round 13), then tests each rule on a true board with one move. Pre-registration `PREREG_R14.md`, run once on 10,000 new games (378 scored). **6 of 6 held.**

| | Needed | Got |
|---|---|---|
| G1 first disc on an open line, model's rules flip it wrongly | 17%; controls at most 5% | 21.0%; 1.6 and 1.7% |
| G2 separate reading wrong before / after the move | 7% / 16%, jump above 8 points | 4.3% / 20.7% (jump 15.9 to 17.1) |
| G3 third or further on a closed line, flip missed | 28%; controls at most 10% | 39.0%; 5.8 and 7.0% |
| G4 illegal moves needing a missed far flip, above 1% probability | 8%; ordinary at most 2.5% | 15.4%; 1.8% |
| G5 patch false flips / far misses only | +6 / at most +2 points | +8.4 / +0.5 |
| G6 targeted against random lessons | differ by under 0.5 points | 7.19 against 7.32% illegal (as is 7.87%) |

No prediction made: lessons at every position of 4,000 games, 6.70% illegal.

**The report:** (1) it often flips discs without checking that the line is closed; (2) it forgets the far end of long lines. The second is more striking, the first and other false flips matter far more.

## Limits
- The patches correct Argot's copy of the rules, using the real rule for that one situation. They do not change the model.
- Bug 1 shows in the learned rules and in the thoughts. In play it was not clear: in development (`dev/d6.py`) most illegal moves it would explain were no likelier than those from other wrong discs.
- The rules come from a reader trained on 100 true games; the bug report needs true boards.
- Same checkpoint as in development. Controls differ from the model's rules in where their labels come from, not in the learner.
- Fine-tuning settings were barely tuned. A better recipe might separate targeted from random lessons.
