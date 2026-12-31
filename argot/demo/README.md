# Demo page
The page is [`site/argot/`](../../site/argot/), live at https://bentgood2-cmd.github.io/gvr-toolkit/argot/. It replays recorded runs in three views: read a board out of a model's thoughts, flip a disc inside a thought, find and patch the blurred model's wrong rules.
`record.py` makes its `data.json` from the first three unseen games of round 14's test set. It needs both Othello-GPT checkpoints. Nothing runs live in the page.
Percentages quoted in the page come from the locked rounds 11, 12 and 14. On the page's own 12 positions, 267 of 283 flips give exactly the right moves.
Serve `site/argot/` to view it (`python3 -m http.server`), because the page fetches `data.json`.
