# Round 17: the GVR loop on every translation
Each sentence is translated eight times with people and rooms renamed, renamed back, and put to a vote (generate, verify). Unlabelled sentences that pass unanimously become extra examples in a second prompt, which also votes (repair). Qwen2.5-1.5B as released.
Pre-registration `PREREG_R17.md`, run once on 33 wordings hashed before the checker was built (`WORDINGS17.sha256`). **5 of 7 held.**

| | Needed | Got |
|---|---|---|
| P1 loop reads sentences right / gain over a single translation | 75% / 8 points, interval above 0 | 81.8% / 8.6 (1.5 to 15.7) |
| P2 renaming and voting alone | 3 points | 7.1 |
| P3 self-taught examples right | 90% | **85.7% (12 of 14), falsified** |
| P4 five sentences: loop / gain | 78% / 8 points | 83.3% / **7.2 (2.2 to 12.2), falsified** |
| P5 eight sentences: loop / gain | 68% / 5 points | 73.3% / 5.6 (-0.6 to 12.2) |
| P6 voting for the model alone / loop above it | at most 8 / at least 20 points | -0.6 / 32.2 |
| P7 wrong despite 90% of the votes | at least 3% | 7.1% |

For this model the repair step added almost nothing over renaming and voting: 80.3 to 81.8% of sentences, 82.2 to 83.3% at five sentences, 73.9 to 73.3% at eight.

**SmolLM2-1.7B, same script, no predictions** (single, renamed, whole loop): sentences 68.2, 73.7, 82.3%; five sentences 66.7, 69.4, 76.7%; eight 57.8, 60.6, 67.8%. Model alone 51.1 and 42.2%.

**What is left is consistent:** after the loop 26 of 33 wordings are read right every time, 5 wrong every time, 2 mixed. Agreement with itself removes noise, not misunderstanding.

## Limits
- 16 translations per sentence, against 1.
- Five wordings carry most of the remaining error, so results depend on which wordings are chosen. They were written by the author's assistant.
- Dropped in development: asking "did this person move?" as a second check (`dev/dev_moved.py`), right 76% of the time and no help in choosing.
- The pre-registration says "38 or so" unlabelled sentences. The script used 52.
