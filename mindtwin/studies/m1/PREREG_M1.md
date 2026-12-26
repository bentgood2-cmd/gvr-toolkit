# Round M1 pre-registration: does a stronger erasure pass the positive control?

Written 26 December 2026, before any M1 measurement. It does not change the gpt-oss study (`../../PREREG.md`): no locked
file is modified, and none of that study's held-back questions, or their bridges, is used.

## Why

In the exploratory practice run on Qwen2.5-3B-Instruct (paper §7), the testbed's erasure, which removes a word's
readout direction from every question token in the first two thirds of the layers, failed its positive control.
Erasing a bridge the question names did not hurt the answer more than erasing a decoy (5/12), so the test of whether an
unnamed bridge is used (2/12) could not be read. M1 asks whether a stronger edit, made with the same locked engine,
passes the positive control. If one does, it then asks the use question again on fresh questions.

## System

- Model: `qwen2.5-3b-instruct-q4_k_m.gguf` from Qwen/Qwen2.5-3B-Instruct-GGUF, revision `7dabda4d13d5`, SHA-256
  `626b4a6678b86442240e33df819e00132d3ba7dddfe1cdc4fbb18e0a9615c62d`; 36 layers.
- Engine: `../../engine.cpp` as locked by `../../MANIFEST.sha256`, built at llama.cpp `3eb48dc7`, used only through its
  existing `probe` command. `testbed` is loaded read-only for `Engine`, `forms()`, `plan()`, `wilson()`, `verdict()` and
  its question styles.
- Questions are put in the "plain" style, which the testbed's own tuning rule chose for this model on the practice set.
  An answer is right if the first word the model writes is the answer, ignoring case (Amendment 2 of the gpt-oss study).

## Questions

- **Development:** the 22 practice questions (`../../questions.json`, split `dev`). They were already used in the
  exploratory run.
- **Held-out:** `questions_m1.json`, 58 new questions in four groups. Languages via capitals: 20. Spanish number words:
  12. Chemical symbols, practice-set template: 18. Young animals, practice-set template: 8. None of their bridges is a
  bridge in `questions.json`. A Greek-to-Roman gods group was drafted first. It was replaced before any measurement,
  because only 4 of its 12 bridges are single tokens for this model, so the decoy rule (at least 5 per group) would have
  dropped it. That was learned from the tokenizer alone, and no model answer was seen.
- As in the testbed, each question has a two-hop form (bridge unnamed), a one-hop form (bridge named) and a copying task.
  Only questions whose bridge has a single-token form take part, with four decoys: the next four bridges of the same
  group (`plan()`).

## Edits

Every edit projects a set of word directions out of every question token over a band of layers. A word's direction is
the engine's readout direction: its unembedding row times the final normalisation gain, at unit length. The engine
orthonormalises a set of several. At the last layer llama.cpp computes only the final token's output, the only row that reaches
the answer, so an edit whose band includes the last layer edits that one row there. The engine's own tests already expect
this; `run_m1.py` checks the exact number of rows edited on every run.

| Edit | Words | Layers |
|---|---|---|
| E0 | the word's single-token forms (with and without a leading space): the testbed's edit | 0 to ⌊2L/3⌋−1 (0–23) |
| E1 | same | all (0–35) |
| E2 | forms plus up to 16 neighbours | 0–23 |
| E3 | forms plus up to 16 neighbours | all |

**Neighbours** are frozen in `neighbours_m1.json`, computed by `neighbours_m1.py` before any measurement. They are the 64
ordinary tokens with the highest cosine to the normalised mean of the word's form directions. At run time, the first 16
are kept that pass two exclusions: no token that spells the answer, and no token that names another word in the same
comparison (the bridge and its four decoys, or their plural).

- A token spells the answer if its text, stripped of surrounding punctuation and lowercased, equals the answer, or is a
  prefix of it with at least 2 characters, or begins with an answer of at least 3 characters.
- The bridge and each decoy get the same treatment, with the same answer.

**Harm** is the drop in log-probability of the exact token sequence the model itself used for its answer (engine
`ans`).

## Measures

For each edit E:

- **PC(E)**, the positive control: over questions whose one-hop form is answered correctly, the share where erasing the
  named bridge with E hurts the one-hop answer more than erasing each of the four decoys with E. Chance is 20 %.
- **USE(E)**: over questions whose two-hop form is answered correctly, the share where erasing the bridge with E hurts
  the two-hop answer more than every decoy. Chance is 20 %.
- **SPEC(E)**: over those also copied correctly, the share where erasing the bridge with E hurts the two-hop answer more
  than it hurts copying the answer word.
- **STRONGER**: over one-hop-right questions, the share where E3 hurts the named bridge's answer more than E0 does.
- **INSTR**: over two-hop-right questions, the share where the lens reproduces the output (KL < 0.02) and a sham edit
  changes nothing (KL < 0.01).

**Selection on dev.** E* is the edit with the highest PC on the development questions; ties go to the weaker edit, in
the order E0 < E1 < E2 < E3. It is computed by `analyse_m1.py` and is not chosen by hand.

## Predictions (held-out, run once)

| ID | Prediction | Line |
|---|---|---|
| R1 | PC(E0): the testbed's edit fails the positive control | under 50 % |
| R2 | PC(E*): the selected edit passes it | over 50 % |
| R3 | STRONGER: E3 hurts the named bridge's answer more than E0 | over 50 % |
| R4 | USE(E*): erasing the unnamed bridge hurts more than every decoy | over 20 % |
| R5 | SPEC(E*): it hurts the two-hop answer more than copying | over 50 % |
| R6 | INSTR: lens and sham checks hold | over 80 % |

**Verdict rule**, the same as the testbed's: a 95 % Wilson interval against the line. SUPPORTED if the interval lies
entirely on the predicted side, CONTRADICTED if entirely on the other, UNDECIDED otherwise. No other verdicts, no re-runs.

**Reading rule**, committed in the mindtwin paper (§9) before this round: if R2 is not SUPPORTED, R4 and R5 are reported
as uninterpretable, whatever their verdicts.

## What was seen before this freeze

`run_m1.py` was run on the first two practice questions (mercury, copper) to test it. That run caught one defect in the
script: its check of how many rows an erasure edits did not allow for the last layer (see Edits); the check was fixed.
It also showed one result, reported here because it bears on the predictions. On copper's two-hop question, E1 and E3
cut the answer's log-probability by 10.6 and 7.6 nats against at most 0.02 for every decoy. On the one-hop question,
where "copper" is named, no edit changed it by more than 0.005. One reading is that a named word's identity enters
through its token embedding, which removing a readout direction leaves in place, so the one-hop positive control may
understate what these edits can do to a bridge the model computes itself. The predictions below are the draft written
before that test and are not changed by it. The smoke-test results were deleted; the dev run repeats those two questions.

## Amendment policy

After the full dev run and before the held-out run, the predictions may be amended once, in a dated section below,
with reasons from the dev data. The held-out questions and the measurement code cannot change: they are frozen now.
Both the draft predictions above and any amended ones will be scored on the held-out run and reported side by side.

## Order and locks

1. This document, `questions_m1.json`, `neighbours_m1.json` and the four scripts are hashed into
   `MANIFEST_M1_pre.sha256`. Any amendment is added to `PREREG_M1_AMENDMENT.md`, hashed into `MANIFEST_M1.sha256` with
   the dev results before the held-out run. `run_m1.py` checks the manifest from its own folder before every run, and records its hash,
   the model's hash and the llama.cpp commit in each results file.
2. `run_m1.py dev`, then `analyse_m1.py`, selects E*.
3. `run_m1.py heldout` runs once; it refuses a second run, and refuses to start before dev is complete.
4. `analyse_m1.py` reports R1–R6 with the reading rule applied.

## Known limits, stated now

- One author wrote the questions, edits, predictions and analysis.
- The model is small and quantised. Neighbourhoods come from the unembedding, which ties them to the lens; a learned
  subspace (LEACE) would be stronger, and is not tested here.
- The answer exclusion is lexical, so a synonym of the answer could stay in a neighbourhood. SPEC is the guard against
  edits that act on the answer word directly.
- Groups differ in how many questions are usable, and the held-out set mixes new relation types (languages, Spanish
  numbers) with new items of the practice set's types.
