# Round M2 report: round M1 on Llama-3.1-8B-Instruct

Pre-registration: `PREREG_M2.md`, frozen 2026-12-26T09:34Z (`MANIFEST_M2_pre.sha256`, hash `806d824e5cd05efe`). Dev
outcome and "no amendment": `PREREG_M2_AMENDMENT.md`, hashed with the raw dev results at 09:56Z (`MANIFEST_M2.sha256`, hash
`f5a84aa9353e9f9a`). Both were pushed before the held-out run, which ran once.

Model: Llama-3.1-8B-Instruct, Q4_K_M (SHA-256 `7b064f58…`), 32 layers. Engine: the locked `engine.cpp` at llama.cpp
`3eb48dc7`. Question style: "examples", chosen on the practice questions by the testbed's own rule. No locked mindtwin file
and no file of round M1 changed. None of the gpt-oss study's held-back questions or bridges was used.

## Result

Six of seven predictions were supported; S4 was undecided. Of round M1's 58 held-out questions, 56 had a single-token bridge
for this model, and 55 one-hop and 30 two-hop answers were right. By group, the two-hop answers were languages 19,
numbers 6, elements 2 and animals 3.

| ID | Prediction | Held-out | 95 % interval | Line | Verdict |
|---|---|---|---|---|---|
| S1 | The testbed's edit (E0) fails the positive control | 20/55 (36 %) | 25–50 % | under 50 % | SUPPORTED |
| S2 | The all-layer edit (E1) passes it | 40/55 (73 %) | 60–83 % | over 50 % | SUPPORTED |
| S3 | Under E1, erasing the unnamed bridge hurts the two-hop answer more than every decoy | 24/30 (80 %) | 63–90 % | over 20 % | SUPPORTED |
| S4 | Under E1, it hurts the two-hop answer more than copying the answer word | 19/29 (66 %) | 47–80 % | over 50 % | UNDECIDED |
| S5 | S3 on the questions outside the languages group | 10/11 | 62–98 % | over 20 % | SUPPORTED |
| S6 | Erasing in the last third of the layers alone (E4) also hurts more than every decoy | 23/30 (77 %) | 59–88 % | over 20 % | SUPPORTED |
| S7 | Lens reproduces the output and a sham edit changes nothing | 30/30 | 89–100 % | over 80 % | SUPPORTED |

S2 passed, so by the reading rule S3–S6 are interpretable. S1 was supported only narrowly: the upper end of its interval is
49.6 %.

**Replicated:** the testbed's edit fails the positive control; the all-layer edit passes it; and with that edit, the answer
depends on the unnamed bridge. This time the dependence also holds outside the languages group (S5), answering M1's main
caveat. The last third of the layers alone does about as much as all of them (S6).

**Not replicated: specificity (S4).** The comparison with copying the answer word was undecided on this model. It failed
almost entirely within the languages group (10/19). For Llama, the readout direction of " Portugal" is closest to that of
" Portuguese" (its nearest neighbour), so erasing the bridge also hurts copying the answer. For Portugal itself, copying lost
1.08 nats against 0.14 on the two-hop question. Outside languages, the comparison came out 9 of 10, with median two-hop harms
of 4.3 nats (numbers) and 3.5 nats (elements) against copy harms of about 0.6. That split is exploratory, not pre-registered.
**The copying control cannot separate use from a direct effect on the answer when the bridge's direction overlaps the
answer's. For the languages questions on this model, part of the E1 effect may be that direct effect.**

## All five edits (held-out)

| Edit | Positive control | Use | Two-hop above copy | Median two-hop harm, bridge vs strongest decoy |
|---|---|---|---|---|
| E0: forms, layers 0–20 | 20/55 | 16/30 | 13/29 | 0.008 vs 0.008 nats |
| E1: forms, all layers | 40/55 | 24/30 | 19/29 | 0.67 vs 0.033 |
| E2: + neighbours, layers 0–20 | 19/55 | 9/30 | 7/29 | −0.002 vs 0.023 |
| E3: + neighbours, all layers | 39/55 | 22/30 | 19/29 | 1.07 vs 0.081 |
| E4: forms, layers 21–31 only | 41/55 | 23/30 | 19/29 | 0.55 vs 0.025 |

On Llama the testbed's edit detected some use (16/30, above the 20 % chance rate), unlike on Qwen (5/26). But its effects
were tiny: a median harm of 0.008 nats, the same as its decoys'.

## Across the two rounds

| | Qwen2.5-3B (M1) | Llama-3.1-8B (M2) |
|---|---|---|
| Positive control, E0 | 5/53 | 20/55 |
| Positive control, E1 | 39/53 | 40/55 |
| Use, E1 | 25/26 | 24/30 |
| Use, E1, outside languages | 7/7 (not pre-registered) | 10/11 |
| Two-hop above copy, E1 | 24/26 | 19/29 |

## Caveats

- One author; two 4-bit dense models; the gpt-oss target is a mixture-of-experts model.
- The held-out questions were written for M1. They were unseen by this model, but their M1 results were known when M2's
  predictions were written, which is why M2 is framed as a replication.
- S5 rests on 11 questions.
- E2 and E3 can erase the question's clue (Lisbon is among Portugal's neighbours for this model), so they are not interpreted.

## What this means for the gpt-oss study

Both models agree that the testbed's band, which stops at two thirds of the depth, is too weak to show use cleanly. Erasing
across all layers, or the last third alone, does show it. The copying control, which guards against direct effects of
late-layer edits, works only when the bridge's readout direction does not overlap the answer's. The gpt-oss study's
held-back groups (capital, currency, first name of an author) mostly pair bridges and answers that are different words, but
the overlap should be measured from the model before any all-layer gpt-oss round is pre-registered.

## Files

`neighbours_m2.json` (frozen neighbourhoods for this model), `run_m2.py`, `analyse_m2.py`, `results_m2_dev.jsonl`,
`results_m2_heldout.jsonl` (raw), `results_m2.json` (summary).
