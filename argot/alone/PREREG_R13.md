# Round 13: can a blurry model's language clean itself up?
Subject: the championship Othello-GPT checkpoint, no clean model. Rough start: a reader trained on 100 games with true boards. It labels 8,500 further games. Argot learns tree rules from its own running belief, twice over ("self-taught"). For comparison, rules learned from the 100 labelled games only ("label-taught").
Development (10,000 games, seed 8101) gave three failures first, reported in the README: starting from effects alone, inventing a slot language from the model's answers alone, and network-shaped rules.
Development also suggested why self-teaching stalls: the blur is not noise. The model seems to follow slightly wrong rules, and the self-taught language learns those. This round tests that.

Confirmatory: `python3 r13.py games.npz r13.json dev.npz`, once, on 10,000 new games of the model's own play (seed 8301). Test games are ones that occur nowhere else. Moves 5 to 54, all 64 squares, filled discs only. Same checkpoint as in development.
- E1 100 labelled games: the belief (label-taught rules plus reader) is right for at least 81% of discs and beats the reader alone by at least 3 points.
- E2 Self-teaching does not help: the self-taught belief is at least 1 point below the label-taught belief.
- E3 Yet self-taught rules alone, which never see the test game's thoughts, agree with a second, separate reading of the model at least 5 points more often than label-taught rules do.
- E4 Where that reading is wrong about a disc, self-taught rules make the same mistake at least 42% of the time, and at least 10 points more often than label-taught rules (95% interval of the gap above 5 points).
- E5 This is not because self-taught rules are worse in general: where the reading is right, they are wrong no more often than label-taught rules.
Reported without a prediction: 300 and 1,000 labelled games.
