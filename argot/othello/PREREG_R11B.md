# Round 11b: does the method transfer once the games are familiar?
On random games the championship checkpoint (sha256 0a795aee...) gave no colours. Its favourite move there was legal 79% of the time. On games drawn from its own play it is 93 to 99%.
The part finder `parts.py` and every setting are those frozen for round 11. Only the games change: 1,500 of the model's own to learn from, 500 to score. The model has been looked at for legality only. Run once: `python3 sister.py run r11b.json`.
- S1 If unfamiliar games were to blame, at least 18 of the 36 inner colours are found (exact value 95%). Fewer than 9 means the method, not the games, is to blame. In between is undecided.
- S2 A linear probe told the board reads at least 30 of 36 inner colours with r > 0.8, so the board is there to be found.
- S3 The model uses the board: after flipping a disc along the told direction, at least 60% of newly legal moves become more likely (by a factor of e) and at least 60% of newly illegal moves less likely.
