# Round 13: can a blurry model's language clean itself up?
No, and the reason is the result: the blur is not noise. Left to teach itself, Argot learns the model's own slightly wrong rules.
Pre-registration `PREREG_R13.md`, run once on 10,000 new games (400 scored). **5 of 5 held.** All 64 squares, filled discs, moves 5 to 54.

| | Needed | Got |
|---|---|---|
| E1 belief from 100 labelled games | 81%, 3 points over the reader | 85.2%, +4.7 |
| E2 self-taught belief below label-taught | by 1 point | by 2.1 (83.1%) |
| E3 self-taught rules agree with the model more than label-taught | +5 points | +8.9 (81.5 against 72.6%) |
| E4 same mistake where the model is wrong | 42%, +10 points | 48.4%, +13.7 (12.8 to 14.5) |
| E5 not worse where the model is right | at most equal | 11.2 against 19.1% |

No prediction made: belief 89.5% with 300 labelled games, 92.9% with 1,000. Rules told 4,000 full games of boards: 96.0%.

## What failed in development (`dev/`)
- `a1.py`: the effects method of round 11 on this model gives parts with r = 0.34 on average (told probe 0.64).
- `b1.py`, `b4.py`: a slot language trained to predict only the model's answers never learns flipping. It predicts the answers from which squares are filled. Part of this may be the training method: `c1.py` stuck in the same place even with labels.
- `b3.py`: a reader trained on "discs keep the colour they were placed with" just learns that guess.
- `c2.py` to `c4.py`: rules shaped as one network reach 76% even when told every board (`c5.py`); trees reach 92%.

## Limits
- "The model is wrong" means a linear reading of its thoughts is wrong. That reading is separate (other depth, other labelled games) but is still a reading.
- Some discs are harder for any method, which by itself makes mistakes coincide. The label-taught rules are the control for that.
- Games are drawn from the model's own play among legal moves. Same checkpoint as in development.
- The starting reader needed 100 games with true boards. Nothing here works with no outside help.

Development scripts expect `board.py`, `ogpt.py`, `cons.py`, `parts.py`, `invent.py` beside them and data in `/tmp`.
