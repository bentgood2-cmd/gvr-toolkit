# Round 16: ordinary sentences
Qwen2.5-1.5B reads one sentence at a time and writes it in Argot's small language ("Emma -> the library", "David -> where Sarah was", "nobody moves"). Argot runs the program and keeps the state. Twelve worked examples in the prompt, nothing else.
Pre-registration `PREREG_R16.md`, run once on 31 wordings, names and rooms not tried before. **6 of 7 held.**

| | Needed | Got |
|---|---|---|
| M1 single sentences read exactly right | 70% | **67.7%, falsified** |
| M2 worst kind of sentence | 40% | 40.6% ("brings over") |
| M3 five sentences, people placed right | 72% | 72.2% |
| M4 gain over the best rival (the model alone, 42.2%) | 20 points, interval above 8 | 30.0 (21.7 to 38.3) |
| M5 eight sentences | 60% | 66.1% |
| M6 own notes against the model alone | at most 5 points better | 8.9 points worse (33.3%) |
| M7 another story's readings | at most 50% | 26.1% |

M2 and M3 passed narrowly. The thresholds were lowered after a rehearsal on the development wordings and before the test wordings were run.

**SmolLM2-1.7B, same script, no predictions:** 63% of sentences read right. Argot's state against the model alone: 71.7 / 50.6% at three sentences, 56.1 / 41.1% at five, 54.4 / 42.2% at eight. Answering from Argot's note, this model loses most of the gain (44.4% at five).

**How it misreads** (`post16.py`, afterwards, fresh draws): right 65%, right plus an extra move 12%, misses the move 10%, invents a move 8%, wrong person 5%.

## Limits
- All wordings were written by the author's assistant, not collected from real text.
- Sentences about something else, long sentences, pronouns across sentences and new people or places are untested.
- The rival's notes are held to a fixed form, so it cannot fail on formatting. Better prompts might help it, or the reader.
- Readings are not checked. A wrong one stays in the state.

On a machine with 8 GB, run with `MALLOC_ARENA_MAX=2`. Weights as in `../language`.
