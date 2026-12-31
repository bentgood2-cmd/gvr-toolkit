# Argot: a programming language learned from neuralese

Brett Goodwin, Archon Systems Division. Copyright 2026 Brett Goodwin, all rights reserved. Developed with an AI assistant.

Argot reads a latent reasoning model's thoughts, works out which ones mean the same thing by what they *cause*, learns what each instruction
does to them, and compresses that into a small set of invented primitives. The result runs both ways: it decompiles the model's thinking,
and programs written in it run on the model.

**Released models:** [`multi/README.md`](multi/README.md) (current version, CODI-GPT2 and Coconut-GPT2), [`codi/README.md`](codi/README.md) (round 3), [`patch/README.md`](patch/README.md) (a bug found and fixed in the weights), [`loop/README.md`](loop/README.md) (automatic repair), [`skill/README.md`](skill/README.md) (programs installed as words, thoughts passed between models), [`words/README.md`](words/README.md) (thoughts that are not numbers), [`big/README.md`](big/README.md) (48,000-state worlds, hidden switches, goals to programs), [`othello/README.md`](othello/README.md) (a released board-game model), [`blur/README.md`](blur/README.md) (reading a model with no clean switches), [`alone/README.md`](alone/README.md) (why a blurred language cannot clean itself), [`bugs/README.md`](bugs/README.md) (a bug report on a model's rules), [`language/README.md`](language/README.md) (an ordinary language model, with Argot as its memory), [`reader/README.md`](reader/README.md) (the model translates ordinary sentences into Argot), [`gvr/README.md`](gvr/README.md) (a generate, verify, repair loop on every translation), [`ask/README.md`](ask/README.md) (when to ask a person, and a phrasebook for the answers).

## How it works
1. **States.** Write real thoughts into shared probe problems. Two thoughts are the same state if the model then answers alike. The number of states is not given.
2. **Transitions.** Write a state in, let the model run one instruction, read the next thought.
3. **Shared language test.** An instruction must do the same thing at every step, up to renaming. If not, Argot refuses.
4. **Primitives.** Keep the set that gives the shortest total description of everything the model can do (the objective used by Stitch and DreamCoder).
5. **Compiler.** A program is a function on states. Anything equal to two of the model's instructions runs in one ordinary forward pass, with no intervention.

## Use
    pip install torch numpy scikit-learn
    python3 argot.py learn models_r2/F1.pt languages/F1.pkl
    python3 argot.py show languages/F2.pkl
    python3 argot.py run languages/F1.pkl examples/scrambler.argot 4 7 10 --model models_r2/F1.pt
    python3 argot.py read languages/F1.pkl models_r2/F1.pt 5 + 9 '*' 3 - 7

Syntax: primitives and the model's own instructions (`+7`, `*3`), `word^5`, `def name { }`, `repeat n { }`, `when v { } else { }`, `nop`, `# comment`.

## Results, round 2 (confirmatory, each model scored once)
F1: arithmetic, isotropic thoughts. F2: `*` replaced by a random-permutation operator with no human name. 20,000 new problems each.

| | F1 | F2 |
|---|---|---|
| Model's own accuracy | 99.05% | 99.95% |
| Language alone predicts the model's answer | 98.86% (19,771) | 99.95% (19,990) |
| Shuffled codes / untrained-model codes | 5.60% / 5.89% | 4.50% / 4.54% |
| Model's wrong answers reproduced by the language | 0/191 | 0/10 |
| 48-instruction programs: compiled | 98.6%, 4.72 passes | 100%, 14.56 passes |
| 48-instruction programs: text chain baseline | 85.9%, 16 passes | 99.2%, 16 passes |
| Branching programs | 98.48% | 100% |

| Prediction | Outcome |
|---|---|
| S1 23 states | held |
| S2 at least 98% prediction | held |
| S3 controls under 15% | held |
| S4 untrained network refused | held |
| S5 F1 generates exactly 529 functions | **falsified** (41,548) |
| S6 an unnamed primitive on F2 | held |
| S7 F1 48-instruction programs in 1 pass | **falsified** (98.6% correct, but 4.72 passes) |
| S8 F2 needs more passes than the text chain | **falsified** (14.56, fewer) |
| S9 branching at least 95% | held |
| S10 does not reproduce the model's slips | held |
| S11 round-1 extractor refuses F1 | held |

After the run, re-extracting F1 showed one wrong table cell of 1,587 (11 * 17 read as 20, not 3). It makes a spurious primitive, which would account
for S5 and S7. The extractor counted it as a conflict between steps but does not repair it. F2's table has no wrong cells.
The self-repair rule later written for CODI-GPT2 (`codi/xc.py`, `algebra`) corrects that cell and brings the count to exactly 529 (after the fact, not a confirmatory result).

## Round 1 (failed; kept in `round1/`)
States were first defined by k-means geometry. That extractor refused all four models it should have read. Defining states by consequence
fixed it on those models, which then counted as development data. That is why round 2 used newly trained ones.

## Limits
- Toy models: about 0.8 M parameters, 23 possible values, three steps. Released models are covered in `codi/`, `multi/` and `patch/`.
- One register, finite states: every program is a function on 23 states, and loops over them always reduce to a table.
- `when` and long programs use a controller outside the network; only the individual instructions run on it.
- The language captures the model's rule, not its mistakes, so it cannot predict when the model will slip.
- Primitive sets are not unique: repeated runs find different, near-equal sets.
- Labels such as `add3` are checked against what states print. They are for people; extraction never uses them.
- Same author for tasks, extractor and scorer. Some held-out-type problems may overlap training for the older models, not for F1 and F2.

## Files
`extract.py` extraction; `lang.py` language, compiler, machines; `argot.py` command line; `confirm.py` scorer; `train_fresh.py` training;
`PREREG*.md`, `MANIFEST*.sha256` predictions and freezes; `results/` raw results; `tests/` 16 tests. `argot_model.py` is
`neuralese-translator/harness/model.py`. `confirm.py` and `make_heldout.py` expect a gvr-toolkit clone at the path near the top of each file.
Reference design: Stitch (mlb2251/stitch). No Stitch code is used.

## Not in this repository
- The released checkpoints. The round scripts expect them in `/home/claude`; `neuralese-translator/reproduce/` rebuilds that layout.
- `gsm_train.jsonl` and `gsm_test.jsonl` (GSM8K's main split, used by `patch/`, `loop/` and `skill/`), from openai/gsm8k.
- The full-size weight edits (`patch/boarding_patch.pt`, `loop/r6_*_patch.pt`, `skill/r7.pt`, `skill/r7_dev.pt`). The compact versions are here.
- Weights of two abandoned development agents in `big/`.

Some files at the top of a round were improved after its freeze. The scored versions are in `round1/`, `multi/r4_frozen/`, `words/r9_frozen/` and `big/r10_frozen/`.
