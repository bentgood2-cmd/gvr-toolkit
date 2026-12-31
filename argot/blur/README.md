# Round 12: reading a blurry model with a borrowed language
Rounds 11 and 11b found no disc colours in the championship Othello-GPT. Here the language learned from the synthetic model (no board) is lent to it. A linear reader gives every part a calibrated confidence; the language's rules carry those from move to move and each reading corrects them.
Pre-registration `PREREG_R12.md`, run once on 300 unseen games from the model's own play. **8 of 9 held.**

| | Needed | Got |
|---|---|---|
| D1 reading alone, discs right / calibration error | 78% / 0.04 | 80.5% / 0.018 |
| D2 belief | 89%, 8 points over reading and rules | 90.7%, +10.2 and +10.7 |
| D3 belief against a network told the board | +6 points | +9.5 (81.1%) |
| D4 AUC for illegal favourites | 0.78, +0.06 over the model's confidence | 0.836, +0.16 |
| D5 second opinion: removed / legal kept | 25% / 95% | 30.6% (26.8 to 34.4) / 97.0% |
| D6 another game's belief | at most 10% | -8.4% |
| D7 self-cleaning the thought | 5%, above zero | 6.9% (2.4 to 11.4) |
| D8 random edits | at most 2% | -2.5% |
| D9 cleaning, clean model as teacher | 15% | **13.1%, falsified** |

## Limits
- The language comes from a clean sister model. Nothing here learns one from a blurry model alone.
- Same checkpoint as in development; new games, relearned reader.
- The told network sees one thought at a time, the belief also uses the moves and earlier readings. So D3 compares ways of reading, not equal information.
- The belief is overconfident: 98.6% sure where it is 94.2% right.
- Discs are filled inner squares whose colour the language has (35 of 36). Rim colours are missing from it, which limits every correction.
- Editing thoughts changes 8.8% of favourites that were legal; the second opinion changes 3.0%.

`r12.py own_locked.pkl r12.json ../othello/own_games.pkl` reruns it (unzip both `.pkl.gz` files in `../othello` and the one here first). `dev/` holds the exploratory scripts.
