# Round M1 report: a stronger erasure passes the positive control

Pre-registration: `PREREG_M1.md`, frozen 2026-12-26T08:36Z (`MANIFEST_M1_pre.sha256`, hash `fd3ec43aeb8f36e4`). Dev
outcome and "no amendment": `PREREG_M1_AMENDMENT.md`, hashed with the dev results at 08:48Z (`MANIFEST_M1.sha256`, hash
`1d9823632f99313b`). Both were pushed to GitHub before the held-out run. The held-out run ran once, from 08:48Z; it
survived a restart of the session's worker without interruption.

Model: Qwen2.5-3B-Instruct, Q4_K_M (SHA-256 `626b4a66…`). Engine: the locked `engine.cpp` at llama.cpp `3eb48dc7`.
No locked mindtwin file changed, and none of the gpt-oss study's held-back questions or bridges was used.

## Result

All six pre-registered predictions were supported on the 58 held-out questions. 56 had a single-token bridge; 53 one-hop
and 26 two-hop answers were right. The edit selected on dev was E1, which erases the same word directions as the testbed but
across all layers instead of the first two thirds.

| ID | Prediction | Held-out | 95 % interval | Line | Verdict |
|---|---|---|---|---|---|
| R1 | The testbed's edit (E0) fails the positive control | 5/53 (9 %) | 4–20 % | under 50 % | SUPPORTED |
| R2 | The selected edit (E1) passes it | 39/53 (74 %) | 60–84 % | over 50 % | SUPPORTED |
| R3 | E3 hurts the named bridge's answer more than E0 | 50/53 (94 %) | 85–98 % | over 50 % | SUPPORTED |
| R4 | Under E1, erasing the unnamed bridge hurts the two-hop answer more than every decoy | 25/26 (96 %) | 81–99 % | over 20 % | SUPPORTED |
| R5 | Under E1, it hurts the two-hop answer more than copying the answer word | 24/26 (92 %) | 76–98 % | over 50 % | SUPPORTED |
| R6 | Lens reproduces the output and a sham edit changes nothing | 26/26 | 87–100 % | over 80 % | SUPPORTED |

R2 passed, so by the reading rule R4 and R5 are interpretable.

## All four edits (held-out)

| Edit | Positive control (chance 20 %) | Use (chance 20 %) | Two-hop harm above copy harm | Median two-hop harm to the bridge's answer |
|---|---|---|---|---|
| E0: forms, layers 0–23 | 5/53 | 5/26 | 13/26 | 0.00 nats |
| E1: forms, all layers | 39/53 | 25/26 | 24/26 | 1.59 nats |
| E2: forms + 16 neighbours, layers 0–23 | 10/53 | 8/26 | 15/26 | 0.00 nats |
| E3: forms + 16 neighbours, all layers | 33/53 | 23/26 | 26/26 | 4.02 nats |

What mattered was reaching the last third of the layers. Adding neighbours made the edit larger, but less specific: E3 also
hurts more when applied to decoys, so it wins fewer bridge-versus-decoy comparisons than E1. Under E1 the median harm to the
answer was 1.59 nats when the bridge was erased, against 0.025 for the most harmful of its four decoys. Copying the same
answer word lost a median of 0.00 nats.

## Caveats

- **One group carries the two-hop result.** Of the 26 scored two-hop questions, 19 are languages via capitals ("What
  language is mainly spoken in the country whose capital is Lisbon?"), 1 is a Spanish number word, 4 are elements and 2
  are animals. The small groups went the same way (all 7 supported use), but R4 and R5 are mostly about one relation type.
  The positive control is spread more evenly (languages 12/20, numbers 12/12, elements 12/16, animals 3/5).
- **Direct effects.** E1 edits the last third of the layers, which the gpt-oss study left out because edits there can act
  almost directly on the output. The copy task is the guard: erasing "Portugal" leaves copying "Portuguese" untouched
  (languages: median copy harm below 0.0001 nats), while it costs the two-hop answer a median 0.76 nats. A direct lexical
  effect would hurt both.
- **What it shows.** On this model, the answer depends on a state aligned with the bridge's readout direction, and that
  dependence sits at least partly in the last third of the layers. It does not show how the bridge is computed, and a
  direction shared by related words, not the word alone, may be what is used.
- One author, one small quantised model, Q4_K_M weights.

## Defects caught

Two, both in this round's own procedure.

**Freeze of an output file.** `MANIFEST_M1.sha256` hashed `results_m1.json` as it was after the dev analysis, but
`analyse_m1.py` rewrites that file when it adds the held-out section, so the hash no longer matches the final file. The
dev-time file is in the commit pushed before the held-out run (`a95c94e`) and is kept as `results_m1_at_dev.json`. It
matches the manifest, and its dev section is identical to the final file's; `papers/mindtwin/check_paper.py` checks both.
A freeze should hash only inputs and finished outputs, not a file a later step rewrites.

**Row check.** The pre-freeze smoke test (two dev questions) found that `run_m1.py`'s check of how many rows an erasure edits did not allow
for the last layer, where llama.cpp computes only the final token's row. The check was fixed before the freeze; see
`PREREG_M1.md`.

## What this means for the gpt-oss study

The gpt-oss study's locked erasure is E0. On Qwen, E0 failed the positive control on both dev and held-out questions and
could not detect a dependence that E1 found in 25 of 26 questions. If the same holds for gpt-oss, its I3 will fail and, by
the reading rule committed in the paper, P2 and P3 will be uninterpretable. The locked study should still be run as
registered. A separate, pre-registered gpt-oss round with E1 would test the question it cannot. The M1 held-out questions are
unseen by gpt-oss and could serve as its held-out set.

## Files

`questions_m1.json` (held-out questions), `neighbours_m1.json` (frozen neighbourhoods), `run_m1.py`, `analyse_m1.py`,
`results_m1_dev.jsonl`, `results_m1_heldout.jsonl` (raw), `results_m1.json` (summary), `results_m1_at_dev.json` (the summary
as hashed before the held-out run).

```
python3 neighbours_m1.py ENGINE qwen2.5-3b-instruct-q4_k_m.gguf    # only to recompute; the frozen file is in the repo
python3 run_m1.py dev ENGINE qwen2.5-3b-instruct-q4_k_m.gguf
python3 run_m1.py heldout ENGINE qwen2.5-3b-instruct-q4_k_m.gguf
python3 analyse_m1.py
```
