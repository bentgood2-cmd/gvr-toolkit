# Architecture

The neuralese translator is a Generate–Verify–Repair (GVR) loop that turns the continuous "thoughts" of a latent
reasoning model into English glosses, and accepts a gloss only when the model's own behaviour confirms it. It never
reads the true meaning of a latent. The true intermediate values are used only by the scorers, to measure the translator.

```
                 ┌──────────────────────────── vocabulary (what latents can mean) ─────────────────────────────┐
                 │  given (A0–A1)  →  grammar discovery (A2)  →  growth: tables (A3)  →  interchange (A4, A6)  │
                 └──────────────────────────────────────────────┬──────────────────────────────────────────────┘
                                                                 │ readouts: implied answer if latent k held v
 problem ─► latent model ─► latents h1 h2 h3 ─► GENERATE candidate glosses ─► VERIFY by intervention ─► accept / abstain
                                               (logit lens, named clusters,    (substitution, intervention,     │
                                                pseudo-label probe)             transplant into host problems)  │
                                                         ▲                                                      │
                                                         └──────────────── REPAIR (next candidate, rebuilt ◄────┘
                                                                            prototypes, probe, growth)
```

## Components

| Layer | Module | Role |
|---|---|---|
| Latent reasoner | `harness/model.py` | 4-layer, d = 128 GPT (~0.8 M parameters). `run_latent` runs three continuous thoughts (Coconut design: a thought is the last-layer hidden state of the previous position, fed back as the next input embedding) and accepts `override={k: vectors}` to replace latent k and recompute everything downstream. |
| Training | `harness/train*.py` | Coconut curriculum: stage k replaces the first k written steps with k latents; optimizer reset per stage; 10 % mixing of earlier stages. One script per task. |
| Tasks | `harness/model.py`, `task_tree.py`, `task_table*.py` | The hidden algorithm of each model M1–M6. Read only by training and scoring. |
| Translator core | `harness/translator.py` | `encode`, logit lens, prototypes, the `Verifier`, generator C (clusters named by intervention), and `translate`, which runs the G → R1 → C → R3 → R2 stages. |
| Transplant verifier | `harness/verify_trans.py` | `VerifierT`: adds V_trans and swaps into `translator.Verifier`. |
| Vocabulary discovery | `harness/discover.py` | Expression grammar over the inputs; cluster-NMI generation; readout search; intervention scoring. |
| Vocabulary growth | `harness/grow.py` | Readout-first naming, dependency search, learned-table primitives, re-running the grammar. |
| Interchange readouts | `harness/grow2.py`, `harness/grow3.py` | Read an arbitrary latent through the next latent; merge clusters into symbols; recursive (backward) chains. |
| Scorers | `harness/score*.py` | One per round. Compute every reported number with Wilson 95 % intervals; inject faults; read gold. |

## The translation contract

A **gloss** is a claim "latent k of this problem holds value v". Its meaning is fixed by a **readout**
`consequence(problem, k, v)`: the answer the model should give if latent k held v and everything else followed the
problem. The readout comes from the vocabulary:

- given (A0–A1): the left-to-right chain, `((v o2 c) o3 d)` for latent 1;
- discovered (A2): an expression F found in a grammar, verified by intervention;
- grown (A3–A6): a composition of learned tables, for concepts no expression describes.

The verifier never asks whether v is "true". It asks whether the model behaves as the gloss says it should.

## Verifier tests

| Test | Question asked of the model | Introduced |
|---|---|---|
| V_sub | Replace latent k by the prototype of v. Is the answer unchanged? | A0 |
| V_pred | Does the gloss, with the visible inputs, imply the model's answer? (Uses exact task semantics; ablated in A1.) | A0 |
| V_int | Replace latent k by prototypes of 3 other values whose implied answers differ. Does the answer move as the readout predicts (≥ 2 of 3)? | A0; informative-alternatives rule A1 |
| V_trans | Transplant this problem's own latent k into host problems chosen to separate v from every other value. Does every host answer as predicted? | A5 |

Since A1 the verifier is causal-only (V_sub + V_int). Since A5 it is V_sub + V_trans, plus V_int when V_int is informative.

## State and freezing

Everything learned on dev — prototypes, cluster names, probes, the vocabulary, symbol tables, readout tables — is
saved as `results/aN_dev_state_<model>.pkl` and hashed into the round's manifest. A held-out run loads that state;
it never refits anything.
