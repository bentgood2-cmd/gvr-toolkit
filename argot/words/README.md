# Round 9: thoughts that are not numbers
Agents whose only memory is one vector, trained in random text worlds and graded on answers only. Pre-registration: `PREREG_R9.md`. 5 of 8 held.

| | 101a (8x5) | 101b (8x5) | 102 (6x4x3) | 103 (10x6) |
|---|---|---|---|---|
| Z1 states found / true | 40/40 | 40/40 | **70/72** | 60/60 |
| Z2 table entries, at least 98% | 100% | 100% | 98.07% | 99.9% |
| Z3 held-out answers, at least 98% | 100% | 100% | **95.78%** | 99.75% |
| Z4 parts and sizes | 8,5 | 8,5 | 6,4,3 | 10,6 |
| Z5 labels, pooled 95% | 30/30 | 30/30 | 48/51 | 32/32 |
| Z6 60-step programs: length, same meaning | 4.23, 100% | 4.63, 100% | 6.86, 93.3% | 5.09, 99.3% |

Z7 held: handoff raw 43.9 / 44.8%, nothing passed 45.6 / 46.1%, translated 100 / 100% (1,000 each way). Z8 **failed**: the shuffled control was accepted because it was a no-op
(`post9.py`: same table as the unshuffled run). The untrained agent and the text-in-view model were refused. After the round: a true scramble is refused, and three times the thoughts gives 72/72 states
and 1,224/1,224 entries for world 102. `xw.py` was changed after the round only to refuse cleanly when nothing repeats; the scored version is `r9_frozen/xw.py`, which is what `MANIFEST_R9.sha256` refers to.

`decorative/`: a model that sees the whole text and ignores its thoughts. `gpt2_attempt/pros.py`: the same check on a released ProsQA Coconut model (swapping all six thoughts changed 0 of 300 answers).
`gpt2_attempt/train.py` was abandoned (too slow and too large for this machine). `dev/` holds exploratory scripts.
