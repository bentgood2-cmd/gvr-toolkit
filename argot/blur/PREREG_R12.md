# Round 12: reading a blurry model with a borrowed language
Subject: the championship Othello-GPT checkpoint, in which rounds 11 and 11b found no disc colours.
Idea: the clean model's language (round 11: parts and rules, learned without a board) supplies labels for the same games. A linear reader learns to find each part in the blurry model's thoughts, with a calibrated confidence. The language's rules then carry those confidences from move to move, and each new reading corrects them. The result is a running *belief*.
At run time the belief uses only the blurry model's own thoughts, the moves, and the language. The clean model is used to learn the reader, never in scoring, except where named as a teacher.
Development: the 2,000 games of round 11b. Confirmatory: `python3 r12.py own_locked.pkl r12.json ../othello/own_games.pkl`, once, on 2,000 further games from the model's own play (seed 8001, made before development ended, not looked at). The reader is relearned on 1,500; 300 are scored, none of them seen in learning or development. Same checkpoint as in development.

All disc figures are for filled inner squares whose colour the language has (35 of 36). Illegal favourite: the model's highest-scoring move is illegal.
- D1 Reading alone: at least 78% of discs right, calibration error at most 0.04.
- D2 Belief: at least 89% of discs right, and at least 8 points above both the reading alone and the rules alone.
- D3 Belief: at least 6 points above a small network trained on the true board to read the same thoughts.
- D4 The language, run on the belief, separates illegal from legal favourites with AUC at least 0.78, and at least 0.06 better than the model's own confidence.
- D5 Second opinion (model score x (language's probability of legality on the belief + 0.05)): removes at least 25% of illegal favourites and keeps at least 95% of legal ones.
- D6 Control: the same with the belief of another game removes at most 10%.
- D7 Self-cleaning (editing the thought at depths 4 and 5 towards the belief): removes at least 5% of illegal favourites, 95% interval above zero.
- D8 Control: random edits of the same size remove at most 2%.
- D9 Cleaning with the clean model as teacher removes at least 15%.
