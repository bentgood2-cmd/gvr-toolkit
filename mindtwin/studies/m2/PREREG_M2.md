# Round M2 pre-registration: round M1 on another model

Written 26 December 2026, before any M2 measurement. Like M1, it changes no locked mindtwin file and uses none of the gpt-oss
study's held-back questions or bridges.

## Why

Round M1 (`../m1/REPORT_M1.md`) found that on Qwen2.5-3B-Instruct the testbed's erasure (E0, the bridge's word directions
in the first two thirds of the layers) failed the positive control. The same words erased across all layers (E1) passed it,
and then showed the two-hop answer depending on the unnamed bridge in 25 of 26 questions. Two limits were stated. The
model was small and from one family, and 19 of the 26 scored two-hop questions came from one relation type (languages via
capitals). M2 tests whether the finding holds on a larger model from another family, which should answer more two-hop
questions in the other groups. It also asks whether the last third of the layers alone carries the dependence.

## System

- Model: `Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf` from bartowski/Meta-Llama-3.1-8B-Instruct-GGUF, revision
  `bf5b95e96dac0462e2a09145ec66cae9a3f12067`, SHA-256
  `7b064f5842bf9532c91456deda288a1b672397a54fa729aa665952863033557c` (Llama 3.1 Community License). It has 32 layers
  and a separate output matrix.
- Engine: `../../engine.cpp` as locked by `../../MANIFEST.sha256`, built at llama.cpp `3eb48dc7`, through its existing
  `probe` command. `testbed` is loaded read-only.
- Question style: chosen on the practice questions by `testbed`'s own `tune()`, which picks the style with the most right
  answers, ties going to the earlier style. The held-out run uses that choice. There is no accuracy gate.
  First-word scoring as in M1.

## Questions

- **Development:** the 22 practice questions (`../../questions.json`, split `dev`), unseen by this model.
- **Held-out:** round M1's 58 questions (`../m1/questions_m1.json`), unseen by this model. The groups are languages via
  capitals (20), Spanish number words (12), chemical symbols (18) and young animals (8).
- Bridges, decoys, tasks and inclusion rules are exactly as in M1.

## Edits

E0–E3 are as in M1, with the band ending at ⌊2L/3⌋−1 = layer 20 of 0–31. E4 is new.

| Edit | Words | Layers |
|---|---|---|
| E0 | the word's single-token forms (the testbed's edit) | 0–20 |
| E1 | same | 0–31 |
| E2 | forms plus up to 16 neighbours | 0–20 |
| E3 | forms plus up to 16 neighbours | 0–31 |
| E4 | forms | 21–31 (the last third only) |

Neighbourhoods are computed for this model by `neighbours_m2.py`, the M1 method unchanged, and frozen in
`neighbours_m2.json` before any measurement. The exclusions are M1's: no token that spells the answer, and none that names
another word in the same comparison. Harm and the measures PC, USE, SPEC and INSTR are defined as in `../m1/PREREG_M1.md`.

**The edit tested is fixed in advance: E1, M1's finding.** It is not selected on dev, so this is a direct replication. All
five edits are measured and reported on both sets.

## Predictions (held-out, run once)

| ID | Prediction | Line |
|---|---|---|
| S1 | PC(E0): the testbed's edit fails the positive control | under 50 % |
| S2 | PC(E1): the all-layer edit passes it | over 50 % |
| S3 | USE(E1): erasing the unnamed bridge hurts the two-hop answer more than every decoy | over 20 % |
| S4 | SPEC(E1): it hurts the two-hop answer more than copying the answer word | over 50 % |
| S5 | USE(E1) on the held-out questions outside the languages group | over 20 % |
| S6 | USE(E4): the last third of the layers alone also does it | over 20 % |
| S7 | INSTR: lens and sham checks hold | over 80 % |

**Verdict rule:** a 95 % Wilson interval against the line, as in the testbed and M1. **Reading rule**, as in M1: if S2 is
not SUPPORTED, S3–S6 are reported as uninterpretable, whatever their verdicts.

## What was seen before this freeze

The engine was loaded with this model once, to check that it fits in memory and that its lens reproduces the model's
output on one question unrelated to the study ("What is two plus two?"). `neighbours_m2.py` read the model's vocabulary
and output matrix. Its first version ran out of memory on this model, so it now streams the output matrix in blocks. Run
on Qwen2.5-3B, the streamed version reproduced M1's `neighbours_m1.json` exactly: forms and all 64 ordered neighbours, for
all 80 words. No practice or held-out question was put to this model.

## Order, amendments and locks

1. This document, `neighbours_m2.json` and the three scripts are hashed into `MANIFEST_M2_pre.sha256`, committed and
   pushed. `run_m2.py` checks the manifest from its own folder before every run.
2. `run_m2.py dev` chooses the style and measures every edit. Afterwards, `PREREG_M2_AMENDMENT.md` records the dev
   results and either "no amendment" or one amendment with reasons. It is hashed with the raw dev results, not the
   summary file (M1's lesson), into `MANIFEST_M2.sha256`, committed and pushed before the held-out run. The draft
   predictions are scored whatever the amendment says.
3. `run_m2.py heldout` runs once.
4. `analyse_m2.py` reports S1–S7 with the reading rule applied.

## Known limits, stated now

- One author. A 4-bit model. Two families tested in all, both dense transformers, while the gpt-oss target is a
  mixture-of-experts model.
- The held-out questions were written for M1 and seen in M1's results, though never by this model. The predictions repeat
  M1's directions, so they are a replication, not a new hypothesis.
- If this model, like Qwen, answers few two-hop questions outside the languages group, S5 will have few cases and its
  interval will be wide.
- A neighbourhood can include the question's own clue: for this model, Portugal's includes " Lisbon". E2 and E3 then
  partly erase the clue as well as the bridge, so they are reported but not used in any prediction. E1 and E4 erase only
  the bridge's own forms.
