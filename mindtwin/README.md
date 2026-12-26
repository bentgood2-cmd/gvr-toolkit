# mindtwin

Watch a local model choose each word, layer by layer, and experiment on a dormant copy while it talks.

    ./mindtwin

- **Active mind** (green): talks to you. Each column is one word being chosen, bottom layer to top.
- **Dormant twin** (orange): same weights, asleep until used.
  - **Remove / Push**: rewind the twin to that word, take a word out of its state (or force one in) at one layer,
    and compare it with its own untouched run and with four random nudges of the same size.
  - **Mirror**: copy the active mind's state into a twin that never saw your question, and see if it says the same word.

How to read it: the map is a "logit lens" (each layer's state pushed through the model's own output layer). It shows
which words a state leans towards, not a transcript of thought. Early layers are mostly noise. "Shifted the odds" means
the effect was over 0.01 nats and more than twice that of the strongest random nudge. "Changed its next word" means that
and a different top word. In late layers, removing a word mostly just removes a rival for the next word.

Tests: `python3 tests/tiny.py VOCAB.gguf tiny.gguf`, then `python3 tests/test_engine.py ENGINE tiny.gguf`

## Testbed

    ./testbed dev        # practice questions, checks the instrument
    ./testbed confirm    # held-back questions, counts once
    ./testbed report

`PREREG.md` holds the locked predictions, and `MANIFEST.sha256` the hashes that `testbed` checks before every run.
Results go to `/mnt/comfystorage/mindtwin/results`. Tests: `tests/test_probe.py`, `tests/test_testbed.py`.
