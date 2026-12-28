# Round MG pre-registration: rounds M1 and M2 on gpt-oss-20b

Written and frozen 26 December 2026, before any MG measurement, and before anything in this round has been run on gpt-oss. It
changes no locked file of the gpt-oss study (`../../PREREG.md`) and uses none of its held-back questions. It is meant to be run
**after** that study's confirm run. If it is run before, the report says so; nothing here touches the confirm questions in
either order.

## Why

The gpt-oss study's erasure stops at two thirds of the depth. On Qwen2.5-3B (round M1) and Llama-3.1-8B (round M2), that
edit failed its positive control, while the same words erased across all layers passed it and showed the answer depending on
the unnamed bridge (M1 25/26, M2 24/30, including 10/11 outside the languages group). Erasing the last third alone did nearly
as well on Llama. If gpt-oss behaves the same way, the locked study's I3 will fail and its P2 and P3 will be uninterpretable;
MG asks the use question with the edit that worked.

## System

- Model: gpt-oss-20b, as the mindtwin launcher finds it (Ollama's copy if llama.cpp can read it, otherwise
  `ggml-org/gpt-oss-20b-GGUF`), or a file given on the command line. Its size and the SHA-256 of its first 64 MB go into
  every results header, as in the testbed. gpt-oss-20b has 24 layers.
- Engine: `../../engine.cpp` as locked by `../../MANIFEST.sha256`, built by the launcher at llama.cpp `3eb48dc7`, used through
  its existing probe command.
- Style: chosen on the practice questions by `testbed`'s `tune()`; no accuracy gate. First-word scoring.

## Questions, edits, measures

Exactly as round M2 (`../m2/PREREG_M2.md`), with the scripts copied from M2:

- **Development:** the 22 practice questions. **Held-out:** round M1's 58 questions (`../m1/questions_m1.json`), new to gpt-oss.
- Edits, with L = 24 and the band ending at ⌊2L/3⌋−1 = 15:

  | Edit | Words | Layers |
  |---|---|---|
  | E0 | the bridge's single-token forms (the locked study's edit) | 0–15 |
  | E1 | same | 0–23 |
  | E2 | forms plus up to 16 neighbours | 0–15 |
  | E3 | forms plus up to 16 neighbours | 0–23 |
  | E4 | forms | 16–23 |

- Neighbourhoods use M1's method and are computed on the machine that runs the round, from the model it uses, before any
  question is put to it (`neighbours_mg.py`). They are hashed into every results header. On Qwen2.5-3B this code reproduces
  M1's frozen file byte for byte.
- PC, USE, SPEC and INSTR are as defined in M1. The tested edit is fixed in advance: E1.

## Predictions (held-out, run once)

| ID | Prediction | Line |
|---|---|---|
| G1 | PC(E0): the locked study's edit fails the positive control | under 50 % |
| G2 | PC(E1): the all-layer edit passes it | over 50 % |
| G3 | USE(E1): erasing the unnamed bridge hurts the two-hop answer more than every decoy | over 20 % |
| G4 | SPEC(E1): it hurts the two-hop answer more than copying the answer word | over 50 % |
| G5 | USE(E1) outside the languages group | over 20 % |
| G6 | USE(E4): the last third alone also does it | over 20 % |
| G7 | INSTR: lens and sham checks hold | over 80 % |

**Verdict rule:** 95 % Wilson interval against the line. **Reading rule:** if G2 is not SUPPORTED, G3–G6 are uninterpretable,
whatever their verdicts. **G4 caveat, stated now:** in round M2 the copying comparison was undecided because a bridge's
readout direction can overlap its answer's (Portugal and Portuguese). A G4 failure on the languages questions would not by
itself show that the bridge is unused.

## Order and locks: no human step between dev and held-out

`run_mg.py all` does everything in one go:

1. checks `MANIFEST_MG_pre.sha256` (this file and the three scripts);
2. builds the engine and finds the model;
3. computes the neighbourhoods;
4. runs the practice questions;
5. runs the held-out questions, whose header records the SHA-256 of the finished practice results;
6. prints the verdicts.

Nobody looks at the practice results before the held-out run, so no amendment is possible. A stopped run resumes where it
left off. The held-out run refuses to run a second time, and refuses to continue if the practice results have changed.

## Change before any measurement (28 December 2026)

`neighbours_mg.py` now treats every token as ordinary if the model file has no `tokenizer.ggml.token_type` field, which
is optional in GGUF, and it records the output tensor's type and whether token types were present. The aim is that the
run cannot stop on a file without that field. The official gpt-oss-20b GGUF has the field, with its output matrix in Q8_0,
which `gguf` decodes; Ollama's copy could not be checked from here. Checked on Qwen2.5-3B-Instruct: with token types the
file's neighbours equal round M1's for all 80 words; on a copy of the file with the field removed, the old script stopped
(`KeyError`) and the new one ran, with the same first 16 neighbours for all 80 words. Nothing had been run under this
round. The manifest was re-frozen; the first freeze's manifest hash was fbea2007775641b2.

## Known limits

- One author.
- The held-out questions and the predictions come from rounds M1 and M2, so this is a replication on a third model,
  not a new hypothesis.
- gpt-oss is a reasoning model, asked here to answer at once in its answer channel, as in the locked study.
- The run takes hours on a laptop CPU.
