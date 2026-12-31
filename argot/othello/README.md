# Round 11: a released model nobody built for Argot
Othello-GPT (Li et al. 2023; weights converted by N. Nanda) was trained only to predict legal moves. Argot got the model and its answers: no board, no colours, no rules, no number of parts.
Pre-registration `PREREG_R11.md`, everything relearned and scored once on new games: **11 of 11 predictions held**.

| | Needed | Got |
|---|---|---|
| C1 parts found | 90 to 105 | 96 |
| C2 inner colours, exact value 95% | 33 of 36 | 35 |
| C3 filled or empty, 99% | 52 of 60 | 53 |
| C4 rim colours | at most 4 of 28 | 0 |
| C5 split thoughts, not effects | at most 8 (effects: at least 33) | 0 (effects: 35, or 37 among all 200 directions) |
| C6 untrained network | at most 3 | 0 |
| C7 flip one disc, legal set exactly right | 92%; unedited at most 3% | 95.1%; 0.1% (told the board: 96.8%) |
| C8 flip three discs | 82% | 91.0% (told the board: 86.5%) |
| C9 colour depends on "filled" of the same square | 30 | 31 |
| C10 five moves on, all parts / signed parts | 98% / 96% | 98.4% / 97.2% (left unchanged: 73.8% / 51.0%) |
| C11 five moves on, overlap with the model's answers | 0.82 | 0.826 |

After the run (`post11.py`, exploratory): 94.4% of 32,266 captured discs right; 90% of the rules' weight on other squares lies on the line through move and disc (8% by chance).

## Limits
- **It did not transfer.** On the championship checkpoint (human games), run without a prediction, it found no colours and two filled parts. Random games are foreign to that model (favourite move legal 79% of the time), so the cause is not settled.
- Same checkpoint as in development: the test covers new games and new learning, not a new model.
- Rim colours can be read by a probe told the board, but in development flipping them gave the right moves at most 35% of the time. Without them the legal-move predictions stay at about 0.83 overlap.
- One depth (before block 5) and settings chosen in development, where the true board was used for scoring. Flips use discs whose colour was found.
- Earlier work found the board in this model with probes trained on the true board (arXiv:2210.13382, arXiv:2309.00941).

## Files
`parts.py` part finder and reader; `rules.py` the language; `cons.py` effects and edits; `ogpt.py` the model; `board.py` rules, for games and scoring only; `r11.py` the whole round; `dev/` development scripts, which need the folder above on the path.
Weights: `NeelNanda/Othello-GPT-Transformer-Lens` on Hugging Face, `synthetic_model.pth` and `championship_model.pth`, expected in `/home/claude/othello_ckpt`. `gunzip -k r11_language.pkl.gz` for `post11.py`.
