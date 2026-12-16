# Amendments 7–12: a released latent reasoning model (CODI-Llama-3.2-1B)

This folder holds rounds A7–A12: the first tests on a latent reasoning model that was not trained here.

## Model

[`zen-E/CODI-llama3.2-1b-Instruct`](https://huggingface.co/zen-E/CODI-llama3.2-1b-Instruct) (MIT), trained with CODI on GSM8k-Aug.
The checkpoint contains the full Llama-3.2-1B-Instruct weights, CODI's LoRA adapters (r = 128, α = 32) and its projection layer.
`merge.py` folds the LoRA into the base weights (scale α/r = 0.25) and saves bf16 weights; the gated Meta repository is not
needed. The tokenizer and config come from the ungated mirror `unsloth/Llama-3.2-1B-Instruct`.

`codi_model.py` reproduces `zhenyi4/codi` `test.py` inference exactly: question tokens + `<bot>`; six latent iterations, each
feeding `prj(h_last)` back as the next input; then `<eot>` and greedy decoding; answer = last number in the output.
Thoughts h0–h5 are read with the logit lens before the projection, as in CODI's `probe_latent_token.py`.

## Why this round is an audit, not a translation test

Natural word problems have no exact semantics for "what if this step's result were v′". The only readout available is the
problem's reference solution program (GSM8k's `<<expr=value>>` steps). Using it means which step a thought holds is proposed
from the reference values, so this round tests **causal faithfulness**: when a thought appears to hold a step's value, does the
model use it the way the program says? See `PREREG_AMENDMENT_7.md`.

## Tests

| Test | What is substituted | Passes if |
|---|---|---|
| V_sub | the fed latent(s) by a donor latent from another dev problem whose thought reads the same value | the answer is unchanged |
| V_int | the same latent(s) by donors reading 3 other values whose program-implied answers differ | ≥ 2 of 3 answers equal the implied answer |
| Fault | a gloss with a wrong value | rejected |
| Ablations | all six latents zeroed; each latent zeroed; all six transplanted from another problem | (measured) |

"Single" substitutes the one thought the gloss is about; "carriers" substitutes every thought of the problem whose lens reads
the same value.

## Reproduce

```bash
# 1. weights (3.4 GB) and tokenizer/config
curl -L -o codi_ckpt/pytorch_model.bin https://huggingface.co/zen-E/CODI-llama3.2-1b-Instruct/resolve/main/pytorch_model.bin
sha256sum -c MANIFEST_A7_pre.sha256          # includes the checkpoint hash
python3 merge.py                              # writes merged_bf16.safetensors, prj.pt, config.json
# 2. donor bank from dev (~11 min on 2 CPU cores) and the held-out audit (~3.5 h)
python3 audit.py bank
python3 run_heldout_resumable.py
python3 analyze_a7.py heldout
# 3. A8 twin interchange (~20 min)
python3 audit8.py heldout8
python3 analyze_a8.py heldout
# 4. A9 gold-free translator (~45 min)
python3 audit9.py heldout9
python3 analyze_a9.py heldout
# 5. A10 identifiable glosses (~30 min)
python3 test_a10.py
python3 audit10.py heldout10
python3 analyze_a10.py heldout
# 6. A11 occurrence-level twins (~40 min)
python3 test_a11.py
python3 audit11.py heldout11
python3 analyze_a11.py heldout
# 7. A12 route validity + replication (~40 min)
python3 test_route.py
python3 run_a12.py
python3 analyze_a12.py heldout
```

Paths in the scripts point to `/home/claude/codi_real`, `/home/claude/codi_ckpt` and `/home/claude/llama_base`; edit `HERE`
in `codi_model.py` and `audit.py` to run elsewhere. The merged weights are not included in the repository (3 GB); their
SHA-256 is in `MANIFEST_A7.sha256`, and `merge.py` regenerates them from the hashed checkpoint.

## Results

All numbers are on correctly answered problems; files in `results/`. Every prediction's verdict is computed by
`analyze_a7.py` / `analyze_a8.py` from predicates matching the pre-registration.

**A7 (200 held-out problems).** Accuracy 61.5% (123/200). A thought read a reference
intermediate in 88.62% of correct problems (329 glosses). With latents from other problems,
0/329 glosses passed when one thought was swapped and 30/329
(9.12%) when every thought showing the value was. Zeroing all six thoughts changed the answer on
54.47% of problems; zeroing one on 3.25–10.57%. Predictions G1–G9: all held.

**A8 (150 held-out problems, disjoint from A7's).** 37 problems had a valid twin (93 glosses).
Patching the twin's latents into the base run:

| Patch | Reached the predicted answer |
|---|---|
| All six thoughts | 81.08% (30/37) equal the twin's answer |
| Every thought showing the value | 78.49% (73/93) |
| One thought | 21.51% (20/93) |
| Same thoughts, foreign donors reading the twin's value | 60.0% (54/90) |

Paired on 90 glosses: twin 80.0% vs donor 60.0%, exact McNemar p = 0.000277.
Predictions H1–H4 held; H5 (≥ 90% of problems yield a usable twin) was falsified at 52.11%.

**A9 (150 held-out problems, disjoint from A7's and A8's): a gold-free translator.** For each number a thought reads,
expressions over the question's numbers (≤ 3 operands, constants 2, 7, 12, 24, 60, 100) are verified by two twins inside the
problem: tracking (a carrier thought shows the expression's new value) and mediation (patching the twin's carrier latents into
the base run gives the twin's answer). Accepted glosses: 36, on 29.21% of correct problems.
Value precision 85.71% (30/35); concept precision
87.5% (28/32); decoys rejected 34/34.
J1, J4, J5 held; J2, J3, J6 were falsified.

**A10 (150 held-out problems, disjoint from A7–A9): identifiable glosses.** Two twins per question number that appears once, shared
by every candidate; an expression must predict the new value where it contains the edited number and no change where it does not, at
the same thought positions on every twin (Tier R), plus mediation on a change twin (Tier C).
Tier R on 62.34% and Tier C on 46.75% of correct problems; concept precision 99/108 (R) and
74/74 (C); 59/68 gloss units identified; decoys rejected 72/74.
K1–K6 held; K7 (invariance ≥ 80%) was falsified at 57.76%.

**A11 (150 held-out problems, disjoint from A7–A10): occurrence-level twins.** Each occurrence of a number is its own operand
and is edited on its own; every operand of a Tier R gloss needs an informative change twin. 64/64 gloss units identified;
decoys rejected 71/71; Tier C on 39.74% of correct problems with concept precision 35/43.
L1, L5, L6 held; L2, L3, L4 were falsified. Every miss, by our post-hoc reading, is a valid route the reference solution does not use.

**A12 (150 held-out problems, disjoint from A7–A11): route validity and replication.** The frozen A11 translator on a fresh set:
Tier C concept precision 44/44, 65/65 units identified, decoys 61/61, Tier C on 40.23% of correct problems.
A route-validity judge (`route.py`) accepted 29.58% of twin-refuted candidates (its false-positive rate) and both of the set's
2 reference misses; too few to test (M2 falsified). M1, M3–M7 held.

**Reading.** CODI uses the values its thoughts show, stores each across several thoughts, and encodes it in a way that
depends on the problem, so a latent moved to another problem mostly loses its meaning.
