# Round 11: a released model nobody built for Argot
Subject: Othello-GPT (synthetic checkpoint, Li et al. 2023, conversion by N. Nanda; sha256 aef97afb...), trained only to predict legal moves.
Argot receives the model, its input tokens and its own answers. It receives no board, no colours, no rules and no number of parts.
Development used game seeds 1, 5, 11, 12 and base 50. The confirmatory run is `python3 r11.py 9000 r11.json`: every step, learning included, is redone on games never used. It is run once.
The model itself is the one used in development, so this tests new games and new learning, not a new model.

Method: at the thought before block 5, take the gradient of each answer with respect to the thought; split these *effects* into 200 independent directions; keep the ones whose readings snap to a few values (cut placed by the data); find parts that mean something only while another is on; learn one small tree per move x part and per answer.

Predictions (scored by `r11.py` on 400 further games)
- C1 The number of parts found is between 90 and 105.
- C2 At least 33 of the 36 inner squares have a part giving their exact value (mine, yours, empty) at least 95% of the time.
- C3 At least 52 of the 60 playable squares have a part saying whether they are filled, right at least 99% of the time.
- C4 At most 4 of the 28 rim colours are found.
- C5 Control: splitting the thoughts themselves instead of their effects (same algorithm, all 200 directions, same games) gives at most 8 colours with |r| > 0.8, against at least 33 for effects.
- C6 Control: an untrained network of the same shape (`untrained`) gives at most 3 inner colours at 95%.
- C7 Flipping one disc: the model's legal-move set (answers above 1%) then equals the true set for the flipped board in at least 92% of 1,000 cases in which the set changes (only discs whose colour was found, a choice made by the scorer); at most 3% without the edit.
- C8 Flipping three discs at once: at least 82%.
- C9 For at least 30 colours, the part they depend on is "filled" for the same square.
- C10 Five moves on, language alone: at least 98% of all parts and 96% of the signed parts right.
- C11 Five moves on, language alone: overlap (intersection over union) with the model's own answers at least 0.82.
Reported without a prediction: the told-the-board flip, ten moves on, and the same script on the championship checkpoint (trained on human games; random games are foreign to it).
