# Round 14: a bug report on a model's rules
Subject: the championship Othello-GPT checkpoint. Argot learns the model's rules as in round 13 (rough reader from 100 true games, then two rounds of self-teaching on 8,500 games). Each learned rule is then given a *true* board and one move, so that wrong rules are told apart from wrong starting information.
Controls: the same trees, same games, same leaf size, taught from (a) true boards, (b) true boards with 19% random label noise. A blind spot of the method would show there too.
All situations concern an opponent's disc just before the move. "Closed line": it should flip. "Open line": the run of discs from the move ends at a gap or the edge, so it should not.
Development: the games of round 13. Confirmatory: `python3 r14.py games.npz r14.json ../alone/dev_games.npz ../alone/games.npz`, once, on 10,000 new games (seed 8401); test games occur nowhere else. Same checkpoint as in development.

- G1 The model flips on open lines. For the disc next to the move on an open line, the model's rules are wrong at least 17% of the time, both controls at most 5%.
- G2 It shows in the thoughts. A separate reading of the model gets that disc wrong at most 7% of the time before the move and at least 16% after (95% interval of the jump above 8 points).
- G3 The model forgets far discs. For discs third or further along a closed line, its rules are wrong at least 28% of the time, both controls at most 10%.
- G4 It shows in play. Illegal moves that would be legal only if a disc fourth or further had not flipped get more than 1% probability at least 8% of the time, ordinary illegal moves at most 2.5%.
- G5 Patching only the false flips raises discs right (rules alone, from the opening) by at least 6 points; patching only the far misses, by at most 2.
- G6 The bug list does not make better lessons. Fine-tuning on positions after long captures and on equally many random positions both cut illegal favourites, and differ by less than 0.5 points.
Reported without a prediction: lessons at every position of 4,000 games.
