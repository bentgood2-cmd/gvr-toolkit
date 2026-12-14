# GVR neuralese translator — prototype report

Brett Goodwin · Archon Systems Division · 2026-12-14

## Outcome
A GVR loop translates a latent reasoner's continuous thoughts into checked English glosses ("After step k, the running value is v"),
without ever reading the true intermediate values. On a model whose latents have been pushed out of token space (logit lens reads the
right value 2 times in 4,473), causal-only GVR glossed 98.7% of latent steps with 100% precision (4,417/4,417, Wilson 95% CI 99.91–100%),
and abstained on the rest. The no-repair baseline glossed nothing.

## Setup
- Latent reasoner M1: 4-layer, d=128 GPT (~0.8M params) trained from scratch with the Coconut curriculum (reference: facebookresearch/coconut).
  Task: ((a o1 b) o2 c) o3 d mod 23. Reasons with 3 continuous thoughts, no text.
- M2: M1 fine-tuned under obfuscation pressure (logit lens pushed to uniform, true value's lens score pushed to the mean).
- Generate: logit lens top-3 (reference: CODI probe_latent_token.py); generator C = k-means clusters of latents, each named by
  intervention (substitute the centroid, see which value's implied answers it reproduces).
- Verify (causal-only): V_sub = re-encode the gloss as a latent and substitute it, answer must not change;
  V_int = substitute 3 informative alternative values, answer must move as the gloss semantics predict.
- Repair: next candidates, cluster generator, prototypes rebuilt from verified glosses, probe trained on verified pseudo-labels.
- Gold intermediates are read only by the scorer.

## Results — original pre-registration (M1, held-out, run once)
| # | Prediction | Observed | Verdict |
|---|---|---|---|
| P1 | Accuracy ≥ 90% | 1500/1500 (99.7–100) | Confirmed |
| P2 | Mean-latent ablation drops ≥ 30 pts | 100% → 4.5% | Confirmed |
| P3 | GVR precision > logit-lens accuracy, every step | Both 100% (tie) | **Falsified** (ceiling) |
| P4 | Precision ≥ 95% | 4500/4500 | Confirmed |
| P5 | Repair raises coverage | 100% with and without repair | **Falsified** (ceiling) |
| P6 | Detection ≥ 90% per fault class, false reject ≤ 10% | 98.6% each (98.3–98.9); FR 0/4500 | Confirmed |
| P7 | Causal-only (sub) detects ≥ 80% random faults | 98.6% | Confirmed |
| P8 | Swap test preserves answer ≥ 95% | 4500/4500 | Confirmed |
| P9 | Malformed: 0 crashes, all rejected | 0 crashes, 6/6 rejected | Confirmed |

Every missed fault in P6/P7 was behaviourally identical to the truth (a later "× 0" erases the value), so no behavioural test could catch it.

## Results — Amendment 1 (heldout2, run once)
| # | Prediction | Observed | Verdict |
|---|---|---|---|
| A1 | M2 accuracy ≥ 90% | 1491/1500 = 99.4% (98.9–99.7) | Confirmed |
| A2 | Lens top-1 ≤ 30% every step | 0.07% / 0% / 0.07% | Confirmed |
| A3 | Causal GVR precision ≥ 95% | 4417/4417 (99.91–100) | Confirmed |
| A4 | Coverage ≥ 50% and > lens accuracy | 98.7% (98.4–99.0) vs 0.04%; no-repair 0% | Confirmed |
| A5 | Random-fault detection ≥ 80%, false reject ≤ 10% | 100%; FR 1.25%, all on unverifiable items (0/4417 on verifiable) | Confirmed |
| A6 | M1 regression: precision and coverage ≥ 95% | 100% precision, 98.8% coverage | Confirmed |

Swap test on M2: swapping in another item's latent with the same gloss preserved the answer 4415/4417 (99.95%).


## Results — Amendment 2: discovering the vocabulary (heldout3, run once)
The translator is given only the input tokens, the latents and the model's own answers. It searches 1,048 candidate expressions
(every tree over a, b, c, d with the problem's own operators), ranks them by how well latent clusters line up with them,
finds a readout that explains the model's answers, and verifies by intervention. M3 is a new model whose hidden algorithm is a
tree, (a o1 b) o2 (c o3 d), computed right side first, so the old left-to-right vocabulary is wrong for its first two latents.

| # | Prediction | Observed | Verdict |
|---|---|---|---|
| B1 | M3 accuracy ≥ 90% | 1500/1500 | Confirmed |
| B2 | Hand-given chain vocabulary on M3: coverage ≤ 20% on latents 1–2, precision ≥ 95% | coverage 1.1% / 3.1%; value precision 64/64 | Confirmed (see caveat) |
| B3 | Discovery on M3 recovers c o3 d, a o1 b, full answer | Exactly these, with readouts (a o1 b) o2 z and z o2 (c o3 d); every rival scored 0 under intervention | Confirmed |
| B4 | Discovery on M2 (obfuscated) recovers the chain | a o1 b, (a o1 b) o2 c, answer | Confirmed |
| B5 | M3 with discovered vocabulary: precision ≥ 95%, coverage ≥ 90% | 4454/4454 (99.91–100); coverage 99.0% | Confirmed |
| B6 | M2 with discovered vocabulary: same | 4433/4433 (99.91–100); coverage 99.0% | Confirmed |

Planted wrong glosses: 100% rejected on both models. False rejects (~1%) all fall on items where a later "× 0" makes the latent unverifiable.

**Caveat on B2 (an honest negative):** the 64 glosses the hand-given vocabulary accepted on M3's latents 1–2 had the right *number*
but the wrong *concept* ("running value after step 1" when the latent holds c o3 d). The chain and tree readouts happened to agree on
those items. Scoring by value alone cannot see this. Discovery avoids it because it verifies the concept against the whole dev set,
not item by item.

Bugs caught this round: a numpy integer used as a random seed (crash), and duplicate readouts (wasted checks).


## Results — Amendment 3: a concept outside the grammar (heldout4, run once)
M4's first step is an arbitrary lookup table, T(a, b), so no expression in the grammar describes any of its latents.
Vocabulary growth: when grammar discovery fails, find the latent's readout first (how the answer depends on it), name clusters by
intervention under that readout, find the smallest input set the named value depends on, define a new primitive as a learned table,
add it to the grammar, and re-run discovery.

| # | Prediction | Observed | Verdict |
|---|---|---|---|
| C1 | M4 accuracy ≥ 90% | 1470/1500 = 98.0% (97.2–98.6) | Confirmed |
| C2 | Grammar-only discovery marks all 3 latents unexplained | Latents 1, 2, 3 unexplained; nothing false proposed | Confirmed |
| C3 | Growth finds S = {a, b} (not o1); learned table ≥ 95% correct | S = {a, b}; 496/496 cells match the true table (99.2–100) | Confirmed |
| C4 | Grown grammar recovers latent 2 = t o2 c, latent 3 = (t o2 c) o3 d | Exactly these; readouts (z o2 c) o3 d, z o3 d, z; intervention 1.000 each | Confirmed |
| C5 | M4 translation: precision ≥ 95%, coverage ≥ 90% | 4344/4344 (99.91–100); coverage 98.5% | Confirmed |
| C6 | Regression on M2, M3: same vocabularies, no new primitive | Both unchanged, no primitive; precision 100% on both | Confirmed |

On heldout4, 6.5% of items have an (a, b) cell never seen in dev. Translation still covers them, because verification uses the readout,
not the table, so each verified gloss ("latent 1: t = 19") adds a new, causally checked table cell.

Bugs caught this round:
- **Unknown table cells.** Cells missing from the learned table were stored as −1. The bare hypothesis `t` was then discarded, and in compound
  expressions −1 was silently wrapped mod 23 into a wrong value. As a result, growth found the right concept and then failed to use it, adding
  the same table twice more. Fix: unknown cells are treated as missing in every statistic, and duplicate primitives are refused.
  Regression test `harness/test_unknown_cells.py` fails on the old code and passes on the new.
- The scorer's recovery check had the same wrapping problem; fixed to match.


## Results — Amendment 4: an arbitrary concept, used arbitrarily (heldout5, run once)
M5: v1 = T1(a, b), v2 = T2(v1, c), answer = v2 o3 d, with two random tables. Latent 1 has no arithmetic readout, so Amendment 3 cannot name it.
Interchange readout: substitute latent-1 cluster centroids into other problems, read what latent 2 becomes, learn that as a table per cluster,
merge clusters with identical tables into symbols, then define the symbol as Table(a, b) and the readout as G(symbol, c).

| # | Prediction | Observed | Verdict |
|---|---|---|---|
| D1 | M5 accuracy ≥ 90% | 1494/1500 = 99.6% | Confirmed |
| D2 | Amendment-3 code leaves latent 1 unexplained, proposes nothing false | All 3 latents unexplained, nothing proposed | Confirmed |
| D3 | 21–25 symbols, purity ≥ 95% | 23 symbols; 1446/1446 items with a symbol are pure (99.7–100); 3.6% of items left without a symbol | Confirmed |
| D4 | Learned readout G matches true T2 on ≥ 95% of its cells | 506/506 (99.25–100) | Confirmed |
| D5 | M5 translation: precision ≥ 95%, coverage ≥ 85% | 4358/4372 = 99.7% (99.5–99.8); coverage 97.5%. Latent 1 alone: 1394/1408 = 99.0% | Confirmed |
| D6 | M4 regression: no extra primitive, precision ≥ 95%, coverage ≥ 90% | Only t; 4368/4368; coverage 98.4% | Confirmed |

The discovered vocabulary: latent 1 = "symbol of Table(a, b)", read out through G(z, c); latent 2 = t = G(symbol, c); latent 3 = t o3 d.
Symbols are identified only up to renaming; for scoring they were mapped to true values by majority on dev, before heldout5 was run.

**Weakness found:** wrong symbolic glosses were caught 98.2–98.9% of the time, not 100%. When two symbols give the same latent-2 value for a
problem's c (a column collision in T2), no behavioural test can tell them apart for that problem. Most of latent 1's precision therefore comes
from the generator proposing the right symbol, not from the verifier rejecting wrong ones. Fix for next time: abstain when another symbol has
the same readout for that problem (the symbolic analogue of the "× 0" rule).

Bugs caught this round:
- **Crash from an extra symbol:** a 3-item cluster with the same true value as a 49-item cluster behaved differently when its centroid was swapped
  in, giving 24 symbols where the translator holds 23. Cluster agreement was cleanly bimodal (≥ 0.95 or < 0.5), so the merge threshold was not
  the cause. I used dev gold labels to diagnose this; the fix does not use gold: clusters with fewer than 15 dev items (1%) get no symbol,
  and a symbol count above 23 is refused. Regression test `harness/test_symbol_support.py` fails on the old code and passes on the new.
- The readout was a closure and could not be saved with the dev state; it is now plain data.
- Scorer: an unmapped symbol counted as uncovered instead of wrong; planted faults for a symbolic latent were numbers, not symbols; the purity
  check counted "no symbol" as a symbol. All fixed on dev before the freeze.


## Results — Amendment 5: transplant verification (heldout6, run once, all four models)
New test V_trans: drop the item's own latent into host problems from the dev pool, chosen so that together they separate the gloss from
every other value, and require every host's answer to match the gloss. A latent's meaning should not depend on the problem it came from,
so hosts can separate glosses that the item itself cannot. Old and new verifiers were run on the same items.

| Model | Verifier | Coverage | Precision | Wrong glosses caught | Correct glosses rejected |
|---|---|---|---|---|---|
| M5 (two tables) | old | 97.6% | 99.68% (4355/4369) | 98.6–98.8% (latent 1: 95.8–96.4%) | 2.39% |
| M5 | **new** | **99.93%** | **100% (4473/4473)** | **100%** | **0.07%** |
| M2 (chain, obfuscated) | old | 98.6% | 100% | 100% | 1.38% |
| M2 | **new** | **99.82%** | **100% (4483/4483)** | **100%** | **0.18%** |
| M3 (tree) | old | 99.0% | 100% | 100% | 1.00% |
| M3 | **new** | **100%** | **100% (4500/4500)** | **100%** | **0%** |
| M4 (one table) | old | 98.6% | 100% | 100% | 1.35% |
| M4 | **new** | **99.53%** | **100% (4419/4419)** | **100%** | **0.47%** |

| # | Prediction | Observed | Verdict |
|---|---|---|---|
| E1 | M5 latent-1 wrong-symbol detection ≥ 99.5% (old < 99.5%) | 2984/2984 = 100%; old 95.8–96.4% | Confirmed |
| E2 | M5 latent-1 precision ≥ 99%, coverage ≥ 90% | 1491/1491 (99.74–100); coverage 99.9% | Confirmed |
| E3 | M2 coverage ≥ 99.5%, precision ≥ 99% | 99.82% (99.65–99.91); 4483/4483 | Confirmed |
| E4 | Correct-gloss rejection ≤ 2% on every model | 0.07%, 0.18%, 0%, 0.47% | Confirmed |
| E5 | Random and off-by-one detection ≥ 99.5% on every model | 100% on all four | Confirmed |

The "× 0" items and the table-collision items, which earlier rounds had to abstain on or accept on the generator's word, are now verified.
Across 17,875 accepted glosses on four models, none was wrong. Most of M4's remaining rejections (18 of 21) are on latent 3: transplanting
the final latent does not always fix the host's answer, which suggests the model reads part of the answer from earlier latents.


## Results — Amendment 6: a chain of arbitrary steps (heldout7, run once)
M6: v1 = T1(a, b), v2 = T2(v1, c), answer = T3(v2, d). Only the answer can be named directly. Recursive interchange reads latent 2
through the answer, then latent 1 through latent 2's symbols, and describes each symbol over the inputs plus earlier symbols.

| # | Prediction | Observed | Verdict |
|---|---|---|---|
| F1 | M6 accuracy ≥ 90% | 1497/1500 = 99.8% | Confirmed |
| F2 | Amendment-4 code leaves latents 1 and 2 unexplained, proposes nothing false | All 3 unexplained, nothing proposed | Confirmed |
| F3 | Latent 2 through latent 3 (S′ = {d}), latent 1 through latent 2 (S′ = {c}); 21–25 symbols, purity ≥ 95% | Exactly; 23 and 23 symbols, both 100% pure | Confirmed |
| F4 | Latent 1 = Table(a, b); latent 2 = Table(s1, c) | symbol of Table(a,b); symbol of Table(c,s1); latent 3 = Table(d,s2) | Confirmed |
| F5 | Learned readout tables match T2 and T3 on ≥ 95% of cells | 506/506 and 506/506 | Confirmed |
| F6 | M6: precision ≥ 99% and coverage ≥ 90% on every latent | 4488/4488 (99.91–100); 99.93% coverage, each latent 1496/1496 | Confirmed |
| F7 | M5 regression: precision ≥ 99%, coverage ≥ 95% | 4479/4479; 99.93% | Confirmed |

The old verifier on the same M6 problems accepted 106 wrong glosses (precision 97.55%; 94.57% on latent 1, where an error in
the first table compounds through two more). Final tally across all rounds: 43 of 45 predictions confirmed; P3 and P5 falsified.

## Bugs the loop caught in its own work (Amendments 0–1)
1. Embedding init std 1 → initial loss 79 (smoke test). Fixed to GPT-2's 0.02.
2. Pseudo-label probe crashed when verified labels had one class. Guarded.
3. Tensor passed to `round` in the scorer. Cast to int.
4. Per-item verification took more than 10 minutes for 60 items. Batched: 1,500 items in about 100 s.
5. **Verifier false accepts.** On M2 dev, the no-repair path accepted 74 glosses and all 74 were wrong. These were items where the step's value
   cannot affect the answer, so substitution and intervention pass for any value. Fix: interventions must use alternatives whose implied answer
   differs; if fewer than 3 exist, the gloss is marked unverifiable and the translator abstains.
   Regression test `harness/test_unidentifiable.py` fails on the old verifier and passes on the new one.

## Deviations (DEVIATIONS.md)
- D1: the pre-registered entropy-only penalty left the true value as lens argmax (100%). Added a rank term.
- D2: at strength 1.0 the model collapsed to chance. Used 0.3, ramped in over 1,000 steps. Both changes were made before heldout2 was touched.

## Threats to validity
- One author wrote the code, faults, fixes and predictions. All faults are synthetic.
- **Arbitrary concepts need a named neighbour.** Amendment 4 handles a concept that is arbitrary and used arbitrarily, but only by reading it
  through a later latent that is already named. A concept whose effect is spread over several latents, or a chain of several arbitrary steps
  with no named latent after them, is not handled. Tables over many inputs need more data than a 1,500-item dev set.
- Symbolic concepts are identified only up to renaming. (The weaker item-level verification found in Amendment 4 is fixed by Amendment 5.)
- Transplant verification assumes a latent means the same thing in every problem. A model with context-dependent latents would fail it, which is the right outcome but would cost coverage.
- Learned tables are faithful descriptions, not explanations: "t = Table(a, b)" says what the latent holds, not why.
- Intervention naming uses the task's exact arithmetic semantics to predict effects. Real models only allow approximate semantic predictions.
- Toy model (~0.8M params), one task, one modulus, exact ground truth. M2's obfuscation was trained using gold values. Coconut latents
  may be unusually clean; the CODI and Coconut results in the literature suggest real latent models are messier.
- About 1.25% of steps (where a later step multiplies by 0) are behaviourally unverifiable by any method. The translator abstains there instead of guessing.

## Files
PREREG.md, PREREG_AMENDMENT_1.md, DEVIATIONS.md, MANIFEST*.sha256, harness/ (model, training, translator, scorer, regression test),
data/ (dev, heldout, heldout2), results/ (checkpoints, logs, all results JSON).
Reproduce: `python3 harness/score6.py heldout7 results/model_table3.pt table3 m6`; `python3 harness/score5.py heldout6 results/model_table2.pt table2 m5`; `python3 harness/score4.py heldout5 results/model_table2.pt table2 m5`; `python3 harness/score3.py heldout4 results/model_table.pt table m4`; `python3 harness/score2.py heldout3 results/model_tree.pt tree discover m3`; `python3 harness/score.py heldout`; `USE=causal TAG=_m2c python3 harness/score.py heldout2 results/model_obf.pt`.
