# Argot on a released model: CODI-GPT2

CODI-GPT2 (`zen-E/CODI-gpt2`) answers word problems by thinking in six latent vectors instead of text. Argot was run on it without being told
arithmetic, true values, or how many states there are.

## What was found
- Thought 1 holds the result of the first operation; thoughts 3 and 5 hold the second. Overwriting them makes the model carry on from the new value.
- Thoughts mean the same in either position (development data): one shared alphabet.
- The extractor found 74 states, each printing a different number, and compressed 41 instructions to two primitives, `+3` and `-4`, that spell all 38
  additions and subtractions (18,898 to 2,709 bits). The three multiplications are stored as they are. Development runs chose `+2 -3 *2` and `+4 -3 *2`: the set is not unique.

## Round 3 (pre-registered, new seeds, one run): 12 of 13 predictions held
| Prediction | Result | |
|---|---|---|
| T1 60-95 states, 95% distinct names | 74, all distinct | held |
| T2 self-repair halves wrong + missing cells | 382 to 102 | held |
| T3 at most 5 primitives spelling at least 36 | 2, spelling 38 | held |
| T4 predicts the model, extraction wording, at least 90% | 90.55% (910/1005; 95% CI 88.6-92.2) | held, narrowly |
| T5 new wordings, at least 80% | 81.89% (823/1005; 95% CI 79.4-84.2) | held, narrowly |
| T6 scrambled table under 5% | 0.70% | held |
| T7 refuses shuffled thoughts and the network before CODI training | both refused | held |
| T8 compiled 32-step programs at least 93%, 8 points over the text chain | 99.5% against 70.15% | held |
| T9 under 2 word problems at 32 steps | 2.46 | **falsified** |
| T10 whole program as one word problem under 10% at 8+ steps | 3.5%, 0.5%, 1.0% | held |
| T11 new instruction from one example, at least 95% | 98.47% (581/590) | held |
| T12 thought-to-thought execution under 20% by 16 steps | 2.99% | held |
| T13 same wrong answer as the model under 10% | 0/155 | held |

The model's own accuracy was 97.01% (extraction wording) and 87.56% (new wordings). The language has no answer for 6.3% of problems, which count as misses.

| Program length | Compiled | Word problems | Text chain (3 steps at a time) | Problems | Written out whole |
|---|---|---|---|---|---|
| 4 | 99.0% | 1.09 | 96.0% | 2 | 19.9% |
| 8 | 99.0% | 1.37 | 93.0% | 3 | 3.5% |
| 16 | 99.5% | 1.84 | 85.1% | 6 | 0.5% |
| 32 | 99.5% | 2.46 | 70.2% | 11 | 1.0% |

Deviation: the first attempt ran out of memory at length 32. See `DEVIATIONS_R3.md`. Every earlier number was identical on the replay.

## Limits
- Whole numbers 1-60, three operations, wording patterns I wrote. The step from sentence to instruction (`He buys 5 more` = `+5`) is supplied, not learned.
- The compiler wins by finding a shorter equivalent program, so the model does less work. It does not make the model better at long ones.
- Running one instruction per thought and chaining thoughts fails quickly (46% at 4 steps, 3% at 16).
- More examples made learning a new instruction worse (98.5%, 88.1%, 82.5% for 1, 2, 3): one misread example rules out every route. Voting should fix it; not tested.
- Same model in development and confirmation, with new data. Not yet shown on a second released model.
- States are recognised by the token a thought shows under the model's own output head; they are defined by consequence.

## Run
Needs torch, transformers, safetensors, numpy. Merge the checkpoint with `neuralese-translator/codi_gpt2/merge_gpt2.py` into `/home/claude/codi_gpt2` (path in `rt.py`),
with GPT-2's `tokenizer.json` in `/home/claude/gpt2_base`. Then `python3 demo.py 12 "+5 -3 +9 -8 +4 +4 -6 +7"`.
`dev/` holds exploratory scripts; they expect to be run from this folder.
