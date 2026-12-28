# Checking What a Latent Thought Means: Generate–Verify–Repair Translation of Neuralese, Tested in Thirty-Two Pre-Registered Rounds

Dec 15, 2026 · Brett Goodwin · Archon Systems Division

**Abstract.** Latent reasoning models think in continuous vectors ("neuralese") instead of words, which removes the chain of thought that monitors read. Neuralese has no parallel corpus, so a translation cannot be checked against a reference. We present a Generate–Verify–Repair (GVR) translator that never reads the true meaning of a latent. It proposes English glosses ("after step 1, the running value is 7"), accepts a gloss only when the model's own behaviour confirms it under intervention, and repairs or abstains otherwise. Verification uses four tests:
- substitution of a re-encoded gloss;
- interventions whose effect the gloss predicts;
- transplanting the latent into other problems chosen to separate the gloss from every alternative;
- rejection of malformed glosses.

When the vocabulary is not given, the translator discovers it: it searches a grammar of expressions over the inputs; it grows the grammar with learned tables when no expression fits; and it reads arbitrary concepts through the next latent by interchange. We evaluated the method on eight small latent reasoners trained with a Coconut curriculum, in nine rounds, each pre-registered, frozen by hash and scored once on a fresh held-out set of 1,500 problems, and tested four released latent reasoning models in twenty-three more. On the toy models, including ones whose logit lens reads at chance, whose steps are random tables and whose thoughts were made isotropic, the translator's accepted glosses were almost always correct. Since the transplant verifier was introduced, one accepted gloss and one planted wrong gloss have been shown false, both on the same thought and decided by a single transplant host, and a uniqueness rule removes that case. On four released latent reasoning models trained three different ways (CODI-Llama-3.2-1B and CODI-GPT2 by distillation, Coconut by a curriculum, CoLaR by compression), the gold-free translator identified every gloss unit it accepted, rejected every testable decoy, and verified thoughts on 39–61% of correctly answered problems. The translations exposed a failure shared by all four models: on SVAMP, verified thoughts on wrong answers computed with a number the question never needed 30–75% of the time, against 4–20% on right answers. Used as a monitor, the translator ranks answers beyond a difficulty proxy and supports selective answering. But each training method needs its own monitor, no monitor flags questions that cannot be answered, and when a model is wrong its thoughts rarely contain the right answer, so they cannot repair it. Of 211 pre-registered predictions, 183 held; the twenty-eight falsified ones are reported as such. The evaluation also exposed thirty-four defects in our own tooling, including two verifier soundness defects. The translation results are on toy models with about 0.8 M parameters; on the released model, translation is gold-free but covers about half of the correctly answered problems.

## 1. Introduction

Chain-of-thought reasoning gives a rare view into a model's computation: the intermediate steps are written in words that a person or a monitor can read [12, 11]. Latent reasoning removes that view. Coconut feeds the model's last hidden state back as the next input embedding, so the model reasons in a continuous space and never verbalises its steps [1]; CODI distils explicit reasoning into continuous thoughts by self-distillation [2]. These methods cut inference cost and can raise accuracy, and they make the reasoning opaque. Monitoring chains of thought has been described as a new but fragile opportunity for AI safety, and moving reasoning into latent space is one way it could be lost [11].

Translating latent thoughts back into language is hard for a basic reason, first stated for learned communication protocols: there is no parallel corpus, no "bilingual speaker" of neuralese and English [5]. Supervised probes need labels for the latent's meaning, which a deployed model does not supply. Decoding through the model's own vocabulary, the logit lens [6], works only while latents stay close to token space; it fails on many models even for ordinary hidden states [7]. Recent work found that latent reasoning tokens in some models can be decoded into gold reasoning traces in a majority of correctly answered cases, and verified candidate steps by checking that vocabulary projections change as expected under modified prompts [4]. That is a generate-then-verify procedure, and it points to the question this paper answers: can a translator be trusted when nothing tells it the right answer?

Our answer is to make the model's own behaviour the verifier. A gloss is a claim about what a latent holds, and a claim has consequences. If latent 1 holds 7, then replacing latent 1 with a representation of 9 should change the answer in a way the gloss predicts, and dropping this latent into a different problem should make that problem behave as if its step 1 were 7. Tests of this kind are interchange interventions, the core operation of causal abstraction analysis [8, 9]. We use them not as an analysis tool applied to a known hypothesis, but as the verifier inside a Generate–Verify–Repair loop that has to find the hypothesis itself.

This paper makes six contributions:

1. **A GVR translator for neuralese** whose acceptance rule uses only the model's behaviour (§4.1–4.3). It never reads the true intermediate values; those are used only to score it.
2. **A transplant test** that separates glosses no single problem can distinguish, closing the two soundness gaps that substitution and intervention leave (§4.3, §D.5).
3. **Vocabulary discovery and growth** (§4.4–4.6): a grammar search over the inputs, learned-table primitives for concepts no expression describes, and interchange readouts that name an arbitrary concept through the latent after it, recursively.
4. **A pre-registered evaluation in nine rounds** (§5–6, Appendix D) on eight models built to defeat the previous round's method, with every prediction scored as written and every deviation recorded.
5. **Four released latent reasoning models** (§D.1–6.4, Appendix D): a causal faithfulness audit of CODI-Llama-3.2-1B on GSM8k, a twin-interchange follow-up that separates redundancy and context from non-use, and a gold-free translator that verifies each gloss inside its own problem, made identifiable by shared twins, invariance tests and occurrence-level edits, and transferred unchanged to CODI-GPT2, where it also works as a gold-free monitor of correctness, and to Coconut and CoLaR, models trained by two other methods.
6. **An account of the boundary** (§7–9): what behavioural verification cannot see, and the defects the loop found in its own tooling.

## 2. Background and related work

**Latent reasoning.** Coconut trains a language model to replace written reasoning steps with continuous thoughts in stages, using a curriculum adapted from earlier work on internalising chains of thought [1, 3]. CODI trains a shared model as teacher (explicit reasoning) and student (continuous reasoning) and aligns their hidden states at the answer token [2]. Our test models follow Coconut's design: each thought is the last-layer hidden state of the previous position, fed back as the next input.

**Interpreting latent reasoning.** CODI's authors decode continuous thoughts with the model's vocabulary head [2]. Dilgren and Wiegreffe study two latent reasoning models and find that latent tokens are often unnecessary on logical-reasoning tasks, and that when they are necessary, gold reasoning traces can be decoded from them in 65–93% of correctly answered cases [4]. Both approaches read latents through vocabulary projections. Our M2 model shows the limit of that route: when training pushes the projection to chance, it reads nothing, while the information is still there and causally used.

**Translating neuralese.** Andreas, Dragan and Klein translated messages between learned agents by matching the beliefs that messages induce in listeners, because no parallel data exists [5]. We share the premise and replace belief matching with intervention: a gloss is correct if the model acts as the gloss says it should.

**Lenses and probes.** The logit lens decodes hidden states with the unembedding matrix [6]; the tuned lens learns an affine map per layer and is more reliable [7]. Linear probes learn to read a property from activations given labels [15]. Our translator uses the logit lens as one generator among several and trains a probe only on its own verified glosses, never on labels.

**Causal abstraction and interventions.** Causal abstraction analysis aligns model representations with variables of an interpretable causal model and tests the alignment with interchange interventions [8]; distributed alignment search learns the alignment [9]. Activation patching localises where information is used [10]. Our verifier tests are interchange interventions, and our discovery stage searches for the high-level variables and their readouts. The difference is that we treat the result as a translation that must be verified item by item, with abstention when behaviour cannot decide.

**Generate–Verify–Repair.** This work is part of the GVR project [17], whose premise is that a generator decides which answers are reachable and a verifier decides which are trustworthy. Here the generator proposes meanings and the verifier is the model itself.

## 3. Problem setting

### 3.1 Test models

Every model reads seven tokens `a o1 b o2 c o3 d`, with numbers in Z₂₃ and operators in {+, −, ×}, then `BOT`, three continuous thoughts h₁, h₂, h₃, then `EOT`, and predicts the answer. Each is a 4-layer, width-128 transformer with tied embeddings, about 0.8 M parameters, trained from scratch with the Coconut curriculum (stage k replaces the first k written steps with k latents; optimizer reset per stage). Table 1 lists the hidden algorithms. Each model was built to defeat the previous round's translator.

| Model | Hidden algorithm (training chain of thought) | Built to test |
|---|---|---|
| M1 | v₁ = a o1 b; v₂ = v₁ o2 c; v₃ = v₂ o3 d | the baseline translator |
| M2 | M1 fine-tuned so the logit lens reads at chance | generation when the lens fails |
| M3 | v₁ = c o3 d; v₂ = a o1 b; v₃ = v₂ o2 v₁ | discovery: order contradicts the obvious guess |
| M4 | v₁ = T[a][b]; v₂ = v₁ o2 c; v₃ = v₂ o3 d | a concept outside the grammar |
| M5 | v₁ = T₁[a][b]; v₂ = T₂[v₁][c]; v₃ = v₂ o3 d | a concept used arbitrarily |
| M6 | v₁ = T₁[a][b]; v₂ = T₂[v₁][c]; v₃ = T₃[v₂][d] | a chain of arbitrary steps |

*Table 1. Test models. T, T₁, T₂, T₃ are fixed random 23×23 tables from published seeds. Operators that a table ignores remain in the input.*

The models answer 98.0–100% of held-out problems correctly. Latents are necessary: replacing all three with the mean latent drops M1 from 100% to 4.53% (68/1,500), the chance level for 23 answers.

### 3.2 Glosses and readouts

A **gloss** is a claim that latent k of a given problem holds value v. Its meaning is fixed by a **readout**, `consequence(problem, k, v)`: the answer the model should give if latent k held v and everything after it followed the problem. For M1 the readout of latent 1 is `(v o2 c) o3 d`. A readout can be given by hand (rounds A0–A1), discovered as an expression (A2), or composed from learned tables (A3–A6).

A translation is **correct** when the accepted v equals the training chain of thought's intermediate value. For an arbitrary concept, which has no canonical name, symbols are mapped to true values by majority on the development set, and the map is fixed before the held-out run (§5.4).

## 4. Method

### 4.1 Generate

Three generators propose values for latent k:
- **G**, the logit lens: the top-3 value tokens of h_k projected through the tied unembedding [6].
- **C**, clusters named by intervention: k-means with 46 clusters on development latents of step k; each centroid is substituted into 30 development problems and named v if the answers match `consequence(·, k, v)` on at least 80% of them. A problem's candidates are the names of its nearest named centroids.
- **R2**, a pseudo-label probe: logistic regression trained only on glosses the verifier has already accepted.

### 4.2 Verify: substitution and intervention

Prototypes are mean development latents per (step, value), built from the translator's own glosses, never from labels. The verifier runs:
- **V_sub**: replace h_k by the prototype of v. The answer must not change.
- **V_int**: replace h_k by prototypes of three other values whose implied answers differ from v's. At least two answers must move to what the readout predicts. If fewer than three such values exist, the value of h_k cannot affect this problem's answer (for example, a later "× 0"), and V_int fails.
- **Malformed glosses** (step or value out of range, wrong types) are rejected without running the model.

A further test, **V_pred**, checks that the gloss and the visible inputs imply the model's answer. It uses the task's exact semantics, which real neuralese would lack, so from round A1 on the verifier is causal-only (V_sub + V_int), and V_pred is reported only as an ablation.

### 4.3 Verify: transplant

V_sub and V_int ask about one problem. When two values imply the same answer for that problem, no test on that problem can tell them apart. V_trans asks other problems. It transplants this problem's own latent h_k into host problems from the development pool, chosen greedily (seeded, at most 6 hosts from 80 scanned) so that, together, they separate v from every other value the latent could hold. Every host must answer as the readout predicts under v. If no set of hosts separates all alternatives, V_trans fails. The test assumes a latent means the same thing in any problem; a model that encoded context-dependent meanings would fail it, which is the correct outcome. From round A5 on, the verifier is V_sub + V_trans, plus V_int when V_int is informative.

### 4.4 Repair

Stages run in order, each only on steps still unglossed: G, then R1 (lens ranks 2–3), then C, then R3 (prototypes rebuilt from verified glosses only), then R2. A step with no verified candidate is left unglossed. The translator abstains rather than guesses.

### 4.5 Vocabulary discovery

When the readout is not given, the translator searches for it.
- **Hypotheses.** Every binary expression tree over the input numbers (each used at most once, in any order) whose internal nodes use the problem's own operator slots (each at most once). Hypotheses with identical values on every development problem are merged, leaving 1,048.
- **Generate.** For latent k, rank hypotheses E by normalised mutual information with 46 k-means clusters of its latents; keep the top 6.
- **Readouts.** For each E, find expressions F over a placeholder z and the unused inputs such that F(E(x), x) equals the model's own answer on at least 99% of development problems.
- **Verify.** Build prototypes by E's value and run substitution and informative interventions on 40 development problems. Accept the (E, F) with the highest success rate if it is at least 0.90; otherwise the latent is **unexplained**.

### 4.6 Vocabulary growth and interchange readouts

For an unexplained latent, the translator grows the vocabulary:
1. **Readout first.** Rank every readout F by observational consistency (within each latent cluster, the share of problems the single best value explains); name centroids by intervention under the best Fs; verify.
2. **Dependency.** Find the smallest set S of input positions on which the named value is a deterministic function, by split-half cross-validated lookup (accuracy ≥ 95%, with ≥ 30% of held-back keys seen).
3. **Primitive.** Define t = Table(S) from development data, add t to the grammar as a new leaf, and re-run discovery. Unknown table cells are treated as missing in every statistic.

When a latent has no arithmetic readout at all, it is **read through the next named latent** (interchange readout): substitute each centroid of latent k into 80 development problems, map the resulting latent k+1 to its named value, and learn that value as a function of (cluster, x_S′) for the smallest S′. Clusters whose learned functions agree are merged into one **symbol**; clusters with fewer than 15 development problems get no symbol. Latent k's readout is latent k+1's readout composed with the learned table G(symbol, x_S′). Round A6 runs this backward from the last latent, so a latent can be read through a latent that is itself named only by symbol, and then describes each symbol over the inputs plus earlier symbols.

## 5. Evaluation protocol

### 5.1 Pre-registration and freezing

Each round followed the same protocol, adapted from pre-registration practice [14]:
1. Write the pre-registration (system under test, conditions, faults, metrics, numbered directional predictions) before any code for the round exists.
2. Generate a fresh held-out set of 1,500 problems with a published seed, disjoint from all earlier sets and from every training stream, and hash the pre-registration and held-out set.
3. Develop on the shared development set (1,500 problems) only.
4. Freeze the code, models and development state by SHA-256 in a manifest; re-check the hashes; run the held-out set once.

Thirty-two held-out sets were used, one per round: nine synthetic (A0–A6, A26, A27), thirteen from the GSM8k test set, six from SVAMP, three from GSM-Plus, and one (A24) of GSM8k and SVAMP problems unseen by Coconut. Every manifest is published; §9 notes the one file pair whose later edits are visible in an earlier manifest.

### 5.2 Conditions

Round A0 tested M1 with the hand-given chain vocabulary. A1 tested M2 with the causal-only verifier. A2 tested discovery on M3 and M2, plus the hand-given vocabulary on M3. A3 tested growth on M4 with regression on M2 and M3. A4 tested interchange readouts on M5 with regression on M4. A5 ran the old and new verifiers on the same problems for M2–M5. A6 tested recursive interchange on M6 with regression on M5. A7 audited the released CODI-Llama-3.2-1B on GSM8k (§D.7); A8 tested why its single-thought swaps failed (§D.8); A9 ran a gold-free translator on it (§D.9); A10 made its glosses identifiable (§D.10); A11 edited each occurrence of a number separately (§D.11); A12 replicated A11 and judged reference misses by route validity (§D.12); A13 ran the frozen A11 translator and A12 judge on a second released model, CODI-GPT2 (§D.13); A14 ran it on every problem as a gold-free monitor (§D.14); A15 added negative evidence and controlled for difficulty (§D.15); A16 ran the frozen monitor on SVAMP with both models (§D.16); A17 tested a gold-free unit check for distractors (§D.17); A18 repaired it with a dependency parser (§D.18); A19 added a category lexicon (§D.19); A20 inserted distractor sentences into problems the model had solved (§D.20); A21 ran the frozen translator, judge and monitor on Coconut (§D.21); A22 built and tested a monitor for Coconut (§D.22); A23 ran that monitor unchanged on SVAMP (§D.23); A24 replicated it on the last fresh problems and tested answer repair (§D.24); A25 tested selective answering and unanswerable questions on fresh GSM-Plus text with both GPT-2-scale models (§D.25); A26 returned to toy models, with thoughts made isotropic by SIGReg (§D.26); A27 diagnosed A26's one false acceptance and tested a uniqueness rule on all eight toy models (§D.27). A28 tested a fourth released model, CoLaR (§D.28); A29 ran CoLaR on SVAMP (§D.29); A30 ran it at a higher compression (§D.30); A31 ran it on GSM-Plus (§D.31).

### 5.3 Faults

To measure the verifier directly, every step of every correctly answered problem receives planted glosses: the true value (clean), the value ± 1 (off-by-one), a uniform other value (random), and, in A0–A1, the next step's value (step swap). For symbolic latents, faults are other symbols. Detection is the share of planted wrong glosses rejected; the false-reject rate is the share of clean glosses rejected. A planted fault whose implied answer equals the true value's is reported as behaviourally identical.

### 5.4 Metrics

Translation is scored on correctly answered problems: **coverage** is the share of steps glossed, **precision** the share of glosses equal to the true intermediate value. Every count is reported with a Wilson 95% interval [13].

## 6. Results

Table 2 summarises the confirmatory translation results; Figure 1 shows coverage and precision against what the logit lens reads.

<!-- TABLE2:BEGIN -->
| Round | Model | Vocabulary | Logit lens top-1 | Coverage | Precision | Random faults rejected | Correct glosses rejected |
|---|---|---|---|---|---|---|---|
| A0 | M1 | given (chain) | 100% (4,500/4,500) | 100% (4,500/4,500) | 100% (4,500/4,500) | 98.64% | 0% |
| A1 | M2 | given (chain) | 0.04% (2/4,473) | 98.75% (4,417/4,473) | 100% (4,417/4,417) | 100% | 1.25% |
| A2 | M3 | discovered | — | 98.98% (4,454/4,500) | 100% (4,454/4,454) | 100% | 1.02% |
| A2 | M2 | discovered | — | 98.97% (4,433/4,479) | 100% (4,433/4,433) | 100% | 1.03% |
| A3 | M4 | grown (table) | — | 98.5% (4,344/4,410) | 100% (4,344/4,344) | 100% | 1.47% |
| A4 | M5 | interchange | — | 97.55% (4,372/4,482) | 99.68% (4,358/4,372) | 98.55% | 2.45% |
| A5 | M2 | as A1–A4 + transplant | — | 99.82% (4,483/4,491) | 100% (4,483/4,483) | 100% | 0.18% |
| A5 | M3 | as A1–A4 + transplant | — | 100% (4,500/4,500) | 100% (4,500/4,500) | 100% | 0% |
| A5 | M4 | as A1–A4 + transplant | — | 99.53% (4,419/4,440) | 100% (4,419/4,419) | 100% | 0.47% |
| A5 | M5 | as A1–A4 + transplant | — | 99.93% (4,473/4,476) | 100% (4,473/4,473) | 100% | 0.07% |
| A6 | M6 | recursive interchange | — | 99.93% (4,488/4,491) | 100% (4,488/4,488) | 100% | 0.07% |

*Table 2. Confirmatory translation results (held-out set of each round, run once; correctly answered problems). Coverage and precision as counts; fault rates over every step of every correctly answered problem. Verifier: substitution + prediction + intervention in A0; causal-only (substitution + intervention) in A1–A4; with transplant from A5. Lens accuracy was recorded only in A0–A1.*
<!-- TABLE2:END -->

<!-- FIG1:BEGIN -->
![Figure 1](figs/coverage_precision.png)

*Figure 1. (a) Coverage of GVR against the accuracy of the unverified logit lens, per model and round. On M2 the lens reads at chance while GVR still glosses almost every step. (b) Precision of accepted glosses; labels give correct/accepted where any gloss was wrong. Markers: observed rate; bars: Wilson 95% interval.*
<!-- FIG1:END -->

The rest of this section gives the findings by theme. Appendix D reports each round in full: its question, design, development evidence, table and verdicts.

### 6.1 Translation on toy models

The models range from a readable chain to models whose logit lens was trained to read at chance (2 of 4,473 correct) and models whose steps are arbitrary random tables. With the transplant verifier, 17,875 of 17,875 accepted glosses on four models were correct, every planted wrong gloss was rejected, and 0–0.47% of correct glosses were rejected. In the final round, recursive interchange read a model built from three chained random tables, and 4,488 of 4,488 of its accepted glosses were correct. Discovery recovered the hidden algorithm of every model it was run on, including one whose order of computation contradicted the obvious guess, and identified arbitrary concepts up to renaming. Table 2 and Figure 1 show the confirmatory results of A0–A6 (Appendix D.0–D.6).

Two later toy rounds tested the method against new pressures. Two toy models whose thoughts were pushed toward an isotropic Gaussian with LeJEPA's SIGReg regulariser, one also with its logit lens trained to read at chance, were translated as well as the others (4,454 of 4,454 and 4,478 of 4,479 accepted glosses correct), and a linear probe still read 99.67–100% of their thoughts: isotropy does not hide what thoughts contain. The one false acceptance on a toy model since A5 came from a transplant decided by a single unlucky host; a uniqueness rule removes it at no measured cost, and the two other scored errors since then were thoughts the model left uncomputed because a later multiplication by 0 erased them, where 200-host transplants confirmed the translator's reading over the reference. (Appendix D.26–D.27.) Across the toy rounds, verification has failed only where no single problem's behaviour could tell two values apart. Each such failure found so far was traced, and either repaired (A1, A5, A27) or shown to be the model's own value (A27).

### 6.2 Translation on released models

On the released CODI-Llama-3.2-1B, a thought's logit lens read one of the reference solution's intermediate values in 88.62% of correctly answered GSM8k problems. Latents copied from other problems almost never moved the answer as the reference solution predicts (none of 329 readings with one thought swapped, 9.12% with every thought showing the value swapped), but latents from a minimally edited twin of the same problem did so for 78.49% of readings when every thought showing the value was replaced, and 21.51% when one was: CODI uses the values its thoughts show, stores each across several thoughts, and encodes it in a way that depends on the problem.

A gold-free translator built on that finding, with expressions over the question's numbers verified by twins inside the problem, accepted 36 glosses on 29.21% of correctly answered held-out problems, 87.5% of the scorable ones matching a reference solution step under the same edit, and rejected every decoy. Twins shared across candidates, editing every number that appears once in the question, with invariance tests for the numbers an expression leaves out, then raised coverage to 46.75% of correctly answered problems for causally verified glosses, all 74 scorable ones matching a reference step, with 86.76% of glosses identified up to algebraic equivalence. On a further held-out set, editing each occurrence of a number separately identified every gloss (64 of 64) and rejected every testable decoy, but only 81.4% of causally verified glosses matched a reference step; by our reading, every miss is a valid decomposition that the reference solution does not use. A mechanical route-validity judge, whose false-positive rate on behaviourally refuted candidates was 29.58%, then found all 2 misses on a fresh set valid; there, 44 of 44 scorable causal glosses matched a reference step and every gloss unit was again identified.

The frozen translator and judge transferred unchanged to a second released model, CODI-GPT2: on 400 held-out problems every gloss unit was identified (133 of 133), every testable decoy was rejected, causal glosses covered 54.73% of correctly answered problems, and 36 of 39 reference misses were route-valid against a control rate of 31.8% (p = 3.7e-15). On a third released model trained by a different method, Coconut, the frozen translator again identified every gloss unit (168 of 168) and rejected every decoy. On a fourth released model, CoLaR, trained by compressing written reasoning into latents, every gloss unit was identified and every decoy rejected. Table S1 summarises the final translator on each released model.

| Round | Model (training) | Data | Accuracy | Gloss units identified | Testable decoys rejected | Correct problems with a verified gloss |
|---|---|---|---|---|---|---|
| A12 | CODI-Llama-3.2-1B (distillation) | GSM8k | 58% (87/150) | 100% (65/65) | 100% (61/61) | 40.23% (35/87) |
| A13 | CODI-GPT2 (distillation) | GSM8k | 37% (148/400) | 100% (133/133) | 100% (149/149) | 54.73% (81/148) |
| A21 | Coconut (curriculum) | GSM8k | 35.75% (143/400) | 100% (168/168) | 100% (162/162) | 41.96% (60/143) |
| A28 | CoLaR (compression) | GSM8k | 44% (88/200) | 100% (91/91) | 100% (49/49) | 51.14% (45/88) |
| A29 | CoLaR (compression) | SVAMP | 50.5% (101/200) | 100% (83/83) | 100% (63/63) | 61.39% (62/101) |
| A30 | CoLaR, speed 5 (compression) | GSM8k | 25.5% (51/200) | 100% (28/28) | 100% (17/17) | 39.22% (20/51) |

*Table S1. The final translator on four released models (held-out sets, each run once). A verified gloss is causally verified (Tier C): patching the twin's latents into the problem changes the answer as predicted.*

On CoLaR, a measure that counted only reference results scored verified glosses low, because CoLaR's thoughts hold operands as well as results. An operand-aware measure, defined after that failure and tested on fresh data, accepted 95.65% (110/115) of them (Appendix D.28–D.29). Prompted to compress more reasoning into each thought, CoLaR lost accuracy (25.5% against 44%) and lens readability, but its translation stayed sound. Coverage, not precision, is the translator's limit on released models: a verified gloss needs a readable value that twins can move.

### 6.3 What the translations reveal

On SVAMP, a dataset with deliberate distractor numbers that CODI was not trained on, the translator showed what goes wrong: 57.25% of the thoughts it verified on CODI-GPT2's wrong answers computed with a number the question never needed, against 5.49% on right answers (75% against 20% on CODI-Llama). On SVAMP, 29.91% of Coconut's verified thoughts on wrong answers used a number the question never needed, against 3.74% on right ones. On SVAMP, CoLaR's verified thoughts on wrong answers used a number the question never needed 34.09% of the time against 3.7% on right ones, so the finding holds on all four released models (Table S2).

| Round | Model | Verified units using a distractor: wrong answers | Right answers | One-sided Fisher p |
|---|---|---|---|---|
| A16 | CODI-GPT2 | 57.25% (79/138) | 5.49% (5/91) | 2.1e-17 |
| A16 | CODI-Llama-3.2-1B | 75% (18/24) | 20% (4/20) | 3.3e-04 |
| A23 | Coconut | 29.91% (35/117) | 3.74% (4/107) | 6.9e-08 |
| A29 | CoLaR | 34.09% (15/44) | 3.7% (3/81) | 8.8e-06 |

*Table S2. Distractor use on SVAMP. A distractor is a question number the reference solution never uses; a unit is a causally verified thought value with its expression.*

A gold-free check for such numbers, based on their units, did not transfer to fresh problems; repaired with a dependency parser and a WordNet category lexicon, on the last fresh set it flagged 27.5% of verified thoughts on wrong answers and none on right ones, with 9 of 11 flags using a real distractor. When one irrelevant sentence was inserted into GSM8k problems the model had solved (GSM-Plus), 79.49% of them flipped to wrong answers, but the translator's signals separated flipped from still-correct answers only weakly. On the last fresh problems the monitor held on both datasets, but the translator could not repair answers: on Coconut's wrong answers the right answer appeared in a thought only 8.11% (GSM8k) and 13.99% (SVAMP) of the time, and answering with a verified thought value instead broke 25 correct GSM8k answers and fixed none. The translator can show how a model went wrong; it cannot supply the right answer (Appendix D.24).

### 6.4 The translator as a monitor

Run on every problem without the gold-answer gate, the translator became a gold-free monitor: answers were right 63.28% of the time when it verified a thought and 35.66% when it did not (AUROC 0.62), and 95.16% of the thoughts it verified on wrong answers were valid partial results, so those errors happened after them. Adding negative evidence (thought values the twins refute) raised the monitor's AUROC to 0.71, and within strata of equal reference-solution length a verified thought multiplied the odds of a correct answer by 4.8 (95% CI 2.4–9.8), so the signal is not just problem difficulty.

CODI's gold-free monitor did not transfer to Coconut. A monitor built for Coconut from positive evidence did: at equal solution length, a thought the translator could explain multiplied the odds of a correct answer by 3.6 (95% CI 2.2–5.9). Run unchanged on SVAMP, out of distribution, Coconut's monitor held (AUROC 0.81 against 0.73 for a difficulty proxy). CoLaR was trained by yet another method, and Coconut's monitor transferred to it (within-stratum AUROC 0.77).

On fresh GSM-Plus text, answering only when the monitor found support raised accuracy from 35.75% to 48.6% for Coconut (on 53.5% of items) and from 40.75% to 72.92% for CODI-GPT2 (on 24%), but neither monitor flagged questions that could not be answered. On SVAMP, CoLaR's selective answering gave 67.61% accuracy against 8.62% when abstaining. On CoLaR too, the monitor did not flag questions that could not be answered (AUROC 0.58). Table S3 collects the monitor results.

| Round | Model | Data | Own monitor | Within-stratum AUROC, own | Other model's monitor | Selective answering: answered / abstained |
|---|---|---|---|---|---|---|
| A15 | CODI-GPT2 | GSM8k | v2 | 0.7354 | — | — |
| A22 | Coconut | GSM8k | c2 | 0.7003 | — | — |
| A23 | Coconut | SVAMP | c2 | 0.8031 | — | — |
| A28 | CoLaR | GSM8k | c2 | 0.7664 | 0.5956 | — |
| A29 | CoLaR | SVAMP | c2 | 0.8078 | 0.6545 | 67.61% / 8.62% |
| A25 | Coconut | GSM-Plus | c2 | 0.7129 | 0.6243 | 48.6% / 20.97% |
| A25 | CODI-GPT2 | GSM-Plus | v2 | 0.7294 | 0.6696 | 72.92% / 30.59% |
| A31 | CoLaR | GSM-Plus | c2 | 0.6848 | 0.6000 | 53.85% / 25.71% |

*Table S3. Monitors on held-out sets. Own monitor: v2 (verified units minus refuted values) for CODI, c2 (explained non-copy values plus whether the answer is among the thoughts) for Coconut and CoLaR. Strata: reference solution length on GSM8k and SVAMP, the question's number count on GSM-Plus. Selective answering answers only when the own monitor is at least 1.*

Two regularities run through Table S3. Each training method needs its own monitor: negative evidence works for CODI, positive evidence for Coconut and CoLaR, and on fresh GSM-Plus text each model's own monitor beat the other's. The kind of evidence seems to follow how a model writes its thoughts, not its architecture or size. And monitors check computation, not answerability: questions with a needed number removed score like answerable ones on all three models tested.

### 6.5 Predictions

<!-- TALLY:BEGIN -->
Of 211 pre-registered predictions, 183 were confirmed and 28 falsified (confirmed/total per round: A0 7/9, A1 6/6, A2 6/6, A3 6/6, A4 6/6, A5 5/5, A6 7/7, A7 9/9, A8 4/5, A9 3/6, A10 6/7, A11 3/6, A12 6/7, A13 6/7, A14 4/5, A15 6/6, A16 8/8, A17 4/6, A18 4/6, A19 5/6, A20 2/6, A21 5/7, A22 7/7, A23 6/7, A24 8/8, A25 9/9, A26 8/8, A27 5/5, A28 6/7, A29 7/7, A30 4/6, A31 5/5). Falsified: P3, P5, H5, J2, J3, J6, K7, L2, L3, L4, M2, N3, O1, U1, U2, V1, V2, W4, Y2, Y4, Y5, Y6, Z6, Z7, R7, CL4, SP4, SP5. Every verdict is computed from the raw results by a predicate written to match the pre-registration text.
<!-- TALLY:END -->

Appendix A lists every prediction with its observed value.

## 7. Errors found in our own tooling

The loop's verification found defects in the translator and its harness, not only in candidate glosses. Two were soundness defects in the verifier:

- **(1) False acceptance on unverifiable steps (A1).** On M2's development set, the no-repair path accepted 74 glosses, all wrong. They were exactly the steps whose value a later "× 0" erases: substitution and intervention pass for any value there. Fix: interventions must use alternatives whose implied answer differs; otherwise the verifier abstains. A regression test fails on the old verifier and passes on the new.
- **(2) Item-level ambiguity for symbols (A4).** Described in §D.4; fixed by the transplant test (A5).

Two affected discovery:

- **(3) Unknown table cells (A3).** Missing cells were stored as −1. The bare hypothesis `t` was discarded, and compound expressions silently wrapped −1 mod 23 into a wrong value, so growth found the right concept, could not use it, and added the same table twice more. Fix: missing values propagate as missing; duplicate primitives are refused. A regression test fails before and passes after.
- **(4) An unsupported extra symbol (A4).** A 3-problem cluster with the same true value as a 49-problem cluster behaved differently when transplanted, producing 24 symbols for a 23-value concept and crashing the translator. Cluster agreement was cleanly bimodal, so the merge threshold was not the cause. We used development-set gold labels to diagnose it; the fix (clusters below 15 problems get no symbol) does not use gold. A regression test fails before and passes after.

Twelve were in the CODI harness. Eleven were found before the affected freeze. In A20, a development analysis reused A18's evaluator, which loads the SVAMP data shim and silently replaced the GSM-Plus questions; a lookup error exposed it. In A17, the singulariser turned "peaches" into "peache" (consistently, so no development number changed). In A18, a driver generated from A17's still read A17's split file; a dry run caught it. One was found after its run: in A19, the Mantel–Haenszel routine returned "undefined" instead of 0 when no flagged problem was answered correctly, which falsified W4 by the frozen code; the verdict stands (§D.19). In A10, the constant decoy could replace a never-edited operand, and "some carrier reads the prediction" let a gloss pass on another quantity's thoughts (both described in §D.10). In A9, the generator produced the same gloss twice when a constant duplicated a number in the question ("(17 + 7)" and "(7° + 17)"); constants equal to a question number are now dropped. In A8, twins changed a number that the reference program used twice for different quantities (for example 4 pages and "/4" days) and re-executed both, giving wrong predictions; twins now change only numbers that appear once in the question and once as a program input. In A7: the rotary-embedding buffer left on the meta device; checkpoint keys of an unused training head collapsing to an empty name; an answer extractor that differed from CODI's reference; and a logit lens applied after CODI's projection, where it reads nothing, instead of before it. Eleven were harness defects of the earlier rounds: an embedding initialisation that gave an initial loss of 79; a pseudo-label probe that crashed when verified labels had one class; a tensor passed to `round`; per-item verification too slow to run (batching took 60 problems from more than 10 minutes to about 1,500 problems in 100 s); a numpy integer used as a random seed; duplicate readouts that wasted checks; a readout stored as a closure that could not be saved; a recovery metric with the same wrapping error as item (3); and three scorer errors for symbolic latents (unmapped symbols counted as uncovered, planted faults expressed as numbers, and "no symbol" counted as a symbol).

All were found and fixed on development data before the affected round's freeze.

One was in a held-out run (A26). The run command re-checked the freeze from the wrong directory, where the manifest's relative paths did not resolve, so the check failed and skipped M7's run while M8's went ahead. No held-out number had been seen; the frozen files were verified unchanged and M7 was then run once (`sigreg/RUNLOG_A26.md`).

Three more came from A26's held-out result and A27's development. The transplant verifier accepted a second value for one thought when a single unlucky host decided; the uniqueness rule repairs it (§D.27). A cost measurement re-checked glosses with the wrong stage's prototypes. The first regression test moved the failing item to another position in the list, which changes its transplant hosts, so it did not reproduce the defect. The last two were fixed before A27's freeze.

One was in A28's frozen analysis, which computed the metrics but did not apply the predictions. A scoring script applying the pre-registered thresholds was written and hashed after the freeze, before any held-out output existed (`colar/RUNLOG_A28.md`).

Two were in the published record, found by the reproduction kit (`neuralese-translator/reproduce/`), which rebuilds the workspace from the repository and checks every freeze against it. The repository's copy of A17's manifest was taken 50 seconds before the freeze was completed, so it lacked seven of the frozen manifest's 26 lines (the merged checkpoint and six imported scripts); its 19 lines were identical to the frozen ones and every added file is unchanged, and the frozen manifest now replaces the copy (`svamp_units/RUNLOG_A17.md`). A27's pre-registration froze a draft of `verify_unique.py` that was never published; it differs from the final `harness/verify_unique.py` only in how it names the harness folder, and it is now published (`uniqueness/prereg/`). Neither affects a result: with both corrected, all 51 round manifests verify against the rebuilt workspace and every held-out analysis from A7 to A31 reproduces its published result.

## 8. Discussion

**What behavioural verification guarantees.** An accepted gloss says that, under the tested interventions, the model behaves as if the latent held that value. It does not say the latent holds nothing else. The swap test (latents with the same gloss are interchangeable) gives evidence that the glosses were complete for these models: 4,500 of 4,500 swaps on M1 and 4,415 of 4,417 on M2 preserved the answer. On larger models, a latent can carry several variables at once, and a gloss of one of them could pass every test while leaving the rest unexplained.

**Abstention is a feature.** Some values cannot affect a problem's answer. Before the transplant test, the honest response was to abstain, and the translator did, at a cost of about 1% coverage. The transplant test recovers those steps by asking other problems, which is possible only because the latent's meaning does not depend on the problem it came from.

**Generator versus verifier.** In A4 the precision of the symbolic latent came mostly from the generator. A translator's reported precision is a joint property of both; the planted-fault test measures the verifier alone and should be reported alongside precision.

**Decoding is not translation, and latents do not travel.** On CODI, a thought's lens reading matched a reference value in most problems, and twin interchange showed that the value is used. But the same latent placed in another problem lost most of its meaning, and no single thought carried a value alone. A translator for real models has to verify inside the problem it explains.

**Value versus concept.** The 64 glosses in §D.2 were numerically right and conceptually wrong. A translation can be scored as correct while it misdescribes what the model computed. Concept-level verification, which tests a hypothesis across many problems, is what prevents this, and it is a reason to discover the vocabulary rather than assume it.

**Monitors follow how a model writes its thoughts.** Across four released models, negative evidence (values the twins refute) worked for CODI, and positive evidence (values the translator can explain, and the answer appearing among the thoughts) worked for Coconut and CoLaR. CoLaR is a Llama model like CODI-Llama, but trained like Coconut to write its reasoning into its thoughts, and its monitor behaved like Coconut's. The data matter too: refuted values carried no signal on Coconut with GSM8k, where they occur on almost every problem, and strong signal on SVAMP (Appendix D.23).

**Translation explains failures; it does not fix them.** The clearest model-level finding is a failure mode: on wrong answers, verified thoughts often compute with a number the question never needed, on all four released models. But the thoughts of a wrong answer rarely contain the right one, so substituting a verified value breaks more answers than it fixes (Appendix D.24). A monitor can tell when a model's thoughts support its answer, and with selective answering it can withhold the rest. It cannot tell whether the question supplied what the computation needed.

## 9. Limitations and threats to validity

- **Toy models for translation.** Every translated model has about 0.8 M parameters, one task family, three latents and a 23-value space, with exact ground truth. The released models (CODI-Llama-3.2-1B and CODI-GPT2) have no exact readout semantics, so their glosses are verified behaviourally and scored against reference solutions and a permissive route judge, not ground truth; the twin test covers only the 52% of problems with a clean one-number edit, and the gold-free translator glossed 29% (A9) and, with shared twins, 47% (A10), 40% (A11) and 40% (A12) of CODI-Llama's and 55% (A13) of CODI-GPT2's correctly answered problems in its causal tier, using expressions of at most three operands. Transfer to frontier models is untested.
- **The grammar and readout space are priors.** Discovery searches expressions over the inputs; growth adds tables over few inputs; interchange readouts need a named neighbour. A concept spread across several latents, or one whose table spans many inputs, is outside what was tested. Learned tables describe a concept extensionally; they do not explain it.
- **Exact semantics in readouts.** Readout predictions are exact in this task. In real models, predicted effects of an intervention would be approximate, and acceptance thresholds would need calibration.
- **Synthetic faults.** All planted faults were generated by deterministic operators; no gloss was written by a language model.
- **One author.** The models, method, faults, fixes and predictions were all produced by one author with an AI assistant. Pre-registration and freezing limit, but do not remove, the risk of choices that favour the method.
- **Obfuscation used gold.** M2's obfuscation penalty used true values during training; a model that obfuscates for its own reasons may differ.
- **An earlier manifest no longer matches two files.** Amendment 1 edited `harness/score.py` and `harness/translator.py` after round A0's confirmatory run (the causal-only option and the verifier fix). Round A0's manifest therefore reports those two files as changed; every later manifest matches in full.
- **A10's tracking rule was amended after pre-registration.** On development data, before the held-out run, "some carrier reads the prediction" was replaced by "the same positions read it on every twin" (`codi/DEVNOTE_A10.md`). The pre-registered rule, computed on the same rows, gives the same verdict on all seven predictions.
- **Reference-based concept scores are weaker than invariance.** A gloss is scored against the reference step only under its change edits; A10 found candidates that matched there and still moved when other numbers were edited.
- **Monitors depend on the model and the data.** On Coconut with GSM8k, refuted values occur on almost every problem, right or wrong, and carry no signal; on SVAMP they predict errors on the same model. On fresh GSM-Plus text, each model's own monitor ranked its answers better than the other model's. Coconut's positive-evidence monitor also worked on CoLaR, a compression-trained Llama model, on GSM8k and on SVAMP. The positive-evidence Coconut monitor was chosen on development data and has been confirmed on two fresh sets, one of them out of distribution, all on one model.
- **The translator monitors; it does not repair.** On Coconut's wrong answers the right answer is rarely in a thought (8.11% on GSM8k, 13.99% on SVAMP), and answering with a verified thought value broke 25 GSM8k answers and fixed none; on SVAMP its gain was not significant.
- **Monitors check computation, not answerability.** On questions with a needed number removed, the monitors scored as on answerable ones for Coconut and CODI-GPT2 (AUROC 0.50 and 0.49) and nearly so for CoLaR (0.58). With selective answering, Coconut still answered 57% of them and CoLaR 50%.
- **Reference values can be wrong about the model.** When a later step multiplies by 0, toy models sometimes store a value other than the algorithm's in the erased thought. Two of the three scored errors since A26 are such cases, confirmed by 200-host transplants; precision against the reference understates the translator there.
- **Small development samples.** In A30 a 40-problem development run, with 7 correct answers, led us to replace predictions that would have held with ones that failed. Development samples have to be large enough to estimate what a prediction is about.
- **Distractor detection still needs the reference.** A17's gold-free unit check fitted its development examples and failed on fresh problems; A18's parser-based repair pointed the right way but flagged too few units to confirm; A19's version with a category lexicon passed, but it flags few thoughts, cannot see same-unit distractors, and was refined over three rounds of one model on one dataset.
- **Reference-based concept scores penalise valid alternative routes.** In A11, every gloss scored wrong was, by our post-hoc reading, a step of a correct solution the reference does not write. A12's route-validity judge supports this on development data, but it is permissive (about 29% of refuted candidates pass), and its held-out test had too few misses to decide; on CODI-GPT2 (A13) it was confirmed.
- **Shared development set.** All rounds developed on the same 1,500 development problems. Each held-out set was fresh and run once, but development choices accumulated across rounds.

## 10. Conclusion

A translator for neuralese does not need a parallel corpus if the model can be asked. Treating each gloss as a claim with predicted consequences, and accepting it only when the model's behaviour confirms those consequences, gave translations with no observed errors across five very different models in the last two rounds, abstained where behaviour could not decide, and found its own soundness defects along the way. The same verifier makes it possible to discover the vocabulary instead of assuming it, including concepts that are arbitrary and used arbitrarily, identified up to renaming. On a released latent reasoning model, the same tests separated three things that decoding alone cannot: CODI uses the values its thoughts show, it stores each across several thoughts, and its encoding depends on the problem, so a latent cannot simply be moved to another problem and keep its meaning. A first gold-free translator, verifying each gloss by interventions inside its own problem, already produces glosses that match a human solution step in most scorable cases; with shared twins, invariance tests and occurrence-level edits, every gloss unit on a fresh held-out set was identified, the glosses that missed the reference solution were, as far as a permissive route-validity judge can tell, CODI taking a different valid route, the frozen translator transferred unchanged to a second released model, and there it works as a gold-free monitor: a verified thought marks a likely correct answer, and on wrong answers the verified thoughts are usually still correct; with negative evidence, the signal holds at equal problem difficulty; and on a dataset with distractors, the verified thoughts on wrong answers show the models computing with numbers the question never needed, and a gold-free unit check, after two failed versions, separated wrong answers from right ones on the last fresh set. Inserted distractor sentences break both models, but on those items the signals separated broken from intact answers only weakly. The translator itself transferred to a third released model trained by a different method (Coconut); its CODI monitor did not, but a monitor built for Coconut from the same translator's positive evidence held on fresh problems.

## Reproducibility

Code, data splits, model checkpoints, development states, raw results, pre-registrations, deviations and SHA-256 manifests are in `neuralese-translator/` of the GVR repository [17]. `harness/verify_manifests.py` checks every freeze. The CODI rounds (A7–A12) are in `neuralese-translator/codi/`; the CODI-GPT2 rounds (A13–A15) are in `neuralese-translator/codi_gpt2/`, the SVAMP round (A16) is in `neuralese-translator/svamp/`, the unit-check rounds are in `neuralese-translator/svamp_units/` (A17), `neuralese-translator/svamp_units_pos/` (A18) and `neuralese-translator/svamp_units_lex/` (A19); the GSM-Plus round (A20) is in `neuralese-translator/gsmplus/`, the Coconut rounds (A21, A22) are in `neuralese-translator/coconut/`, A23 is in `neuralese-translator/coconut_svamp/`, A24 is in `neuralese-translator/coconut_repair/`, A25 is in `neuralese-translator/gsmplus_selective/`, A26 is in `neuralese-translator/sigreg/` (checkpoints `results/model_sig.pt`, `results/model_sigobf.pt`; held-out set `data/heldout8.json`), A27 is in `neuralese-translator/uniqueness/` (scorer `harness/score7.py`, rule `harness/verify_unique.py`, held-out set `data/heldout9.json`), A28 is in `neuralese-translator/colar/`, A29 is in `neuralese-translator/colar_svamp/`, A30 is in `neuralese-translator/colar_speed5/`, and A31 is in `neuralese-translator/colar_gsmplus/`. Each held-out result is reproduced by one command (`docs/USER_GUIDE.md`); every number in this paper is computed from the raw results by `compute_results.py` and checked by `check_paper.py`.

## References

[1] S. Hao, S. Sukhbaatar, D. Su, X. Li, Z. Hu, J. Weston, Y. Tian. Training Large Language Models to Reason in a Continuous Latent Space. arXiv:2412.06769, 2024; COLM 2025.

[2] Z. Shen, H. Yan, L. Zhang, Z. Hu, Y. Du, Y. He. CODI: Compressing Chain-of-Thought into Continuous Space via Self-Distillation. arXiv:2502.21074, 2025.

[3] Y. Deng, Y. Choi, S. Shieber. From Explicit CoT to Implicit CoT: Learning to Internalize CoT Step by Step. arXiv:2405.14838, 2024.

[4] C. Dilgren, S. Wiegreffe. Are Latent Reasoning Models Easily Interpretable? arXiv:2604.04902, 2026.

[5] J. Andreas, A. Dragan, D. Klein. Translating Neuralese. Proceedings of ACL 2017, pp. 232–242.

[6] nostalgebraist. Interpreting GPT: the logit lens. LessWrong, 2020.

[7] N. Belrose, I. Ostrovsky, L. McKinney, Z. Furman, L. Smith, D. Halawi, S. Biderman, J. Steinhardt. Eliciting Latent Predictions from Transformers with the Tuned Lens. arXiv:2303.08112, 2023.

[8] A. Geiger, H. Lu, T. Icard, C. Potts. Causal Abstractions of Neural Networks. NeurIPS 34, 2021.

[9] A. Geiger, Z. Wu, C. Potts, T. Icard, N. Goodman. Finding Alignments Between Interpretable Causal Variables and Distributed Neural Representations. CLeaR 2024.

[10] K. Meng, D. Bau, A. Andonian, Y. Belinkov. Locating and Editing Factual Associations in GPT. NeurIPS 35, 2022.

[11] T. Korbak, M. Balesni, et al. Chain of Thought Monitorability: A New and Fragile Opportunity for AI Safety. arXiv:2507.11473, 2025.

[12] J. Wei, X. Wang, D. Schuurmans, M. Bosma, B. Ichter, F. Xia, E. Chi, Q. Le, D. Zhou. Chain-of-Thought Prompting Elicits Reasoning in Large Language Models. NeurIPS 35, 2022.

[13] E. B. Wilson. Probable Inference, the Law of Succession, and Statistical Inference. Journal of the American Statistical Association 22(158):209–212, 1927.

[14] B. A. Nosek, C. R. Ebersole, A. C. DeHaven, D. T. Mellor. The Preregistration Revolution. PNAS 115(11):2600–2606, 2018.

[15] G. Alain, Y. Bengio. Understanding Intermediate Layers Using Linear Classifier Probes. arXiv:1610.01644, 2016.

[16] M. Turpin, J. Michael, E. Perez, S. Bowman. Language Models Don't Always Say What They Think: Unfaithful Explanations in Chain-of-Thought Prompting. NeurIPS 36, 2023.

[17] B. Goodwin. GVR: Generate → Verify → Repair. Archon Systems Division, 2026. https://github.com/bentgood2-cmd/gvr-toolkit

[18] K. Cobbe, V. Kosaraju, M. Bavarian, M. Chen, H. Jun, L. Kaiser, M. Plappert, J. Tworek, J. Hilton, R. Nakano, C. Hesse, J. Schulman. Training Verifiers to Solve Math Word Problems. arXiv:2110.14168, 2021.

[19] A. Patel, S. Bhattamishra, N. Goyal. Are NLP Models really able to Solve Simple Math Word Problems? Proceedings of NAACL-HLT 2021, pp. 2080–2094.

[20] N. Mantel, W. Haenszel. Statistical Aspects of the Analysis of Data from Retrospective Studies of Disease. Journal of the National Cancer Institute 22(4):719–748, 1959.

[22] J. P. McCrae, A. Rademaker, F. Bond, E. Rudnicka, C. Fellbaum. English WordNet 2019 – An Open-Source WordNet for English. Proceedings of the 10th Global WordNet Conference (GWC 2019), 2019.

[23] Q. Li, L. Cui, X. Zhao, L. Kong, W. Bi. GSM-Plus: A Comprehensive Benchmark for Evaluating the Robustness of LLMs as Mathematical Problem Solvers. Proceedings of ACL 2024.

[24] R. Balestriero, Y. LeCun. LeJEPA: Provable and Scalable Self-Supervised Learning Without the Heuristics. arXiv:2511.08544, 2025.

[25] W. Tan, J. Li, J. Ju, Z. Luo, J. Luan, R. Song. Think Silently, Think Fast: Dynamic Latent Compression of LLM Reasoning Chains. arXiv:2505.16552, 2025.

[26] R. You, Y. Li, M. Liu, W. Wang, L. Nie, W. Li. Parallel Test-Time Scaling for Latent Reasoning Models. Proceedings of ACL 2026, pp. 44703–44717; arXiv:2510.07745.

[21] J. Robins, N. Breslow, S. Greenland. Estimators of the Mantel–Haenszel Variance Consistent in Both Sparse Data and Large-Strata Limiting Models. Biometrics 42(2):311–323, 1986.

## Appendix A. Pre-registered predictions

<!-- APPENDIX_A:BEGIN -->
| ID | Round | Prediction | Observed | Verdict |
|---|---|---|---|---|
| P1 | A0 | Model held-out accuracy ≥ 90% | 1,500/1,500 (100%) | confirmed |
| P2 | A0 | Mean-latent ablation lowers accuracy by ≥ 30 points | full: 100; ablated: 4.53 | confirmed |
| P3 | A0 | For every step, GVR precision > unverified logit-lens top-1 accuracy | step1: precision: 100; lens: 100; step2: precision: 100; lens: 100; step3: precision: 100; lens: 100 | falsified |
| P4 | A0 | GVR precision ≥ 95% (pooled) | 4,500/4,500 (100%) | confirmed |
| P5 | A0 | Repair raises coverage above no-repair coverage while precision stays ≥ 95% | full: 100; no_repair: 100 | falsified |
| P6 | A0 | Full verifier detects ≥ 90% of each fault class; clean false-reject ≤ 10% | clean: 0; off_by_one: 98.64; random: 98.64; step_swap: 98.65 | confirmed |
| P7 | A0 | Substitution-only verifier detects ≥ 80% of random faults | 4,439/4,500 (98.64%) | confirmed |
| P8 | A0 | Swap test preserves the answer in ≥ 95% of pairs | 4,500/4,500 (100%) | confirmed |
| P9 | A0 | Malformed glosses: 0 crashes, all rejected | n: 6; crashed: 0; rejected: 6 | confirmed |
| A1 | A1 | M2 accuracy ≥ 90% | 1,491/1,500 (99.4%) | confirmed |
| A2 | A1 | Logit-lens top-1 accuracy ≤ 30% at every step | step1: 0.07; step2: 0; step3: 0.07 | confirmed |
| A3 | A1 | Causal-only GVR precision ≥ 95% | 4,417/4,417 (100%) | confirmed |
| A4 | A1 | Causal-only coverage ≥ 50% and > logit-lens accuracy | coverage: 98.75; lens: 0.04; no_repair: 0 | confirmed |
| A5 | A1 | Causal-only verifier: random-fault detection ≥ 80%, clean false-reject ≤ 10% | random: 100; clean: 1.25 | confirmed |
| A6 | A1 | Regression on M1: precision and coverage ≥ 95% | precision: 100; coverage: 98.76 | confirmed |
| B1 | A2 | M3 accuracy ≥ 90% | 1,500/1,500 (100%) | confirmed |
| B2 | A2 | Hand-given chain vocabulary on M3: coverage ≤ 20% on latents 1 and 2, precision ≥ 95% | cov1: 17/1,500 (1.13%); cov2: 47/1,500 (3.13%); acc12: k: 64; n: 64 | confirmed |
| B3 | A2 | Discovery on M3 recovers c o3 d, a o1 b, answer | (c o3 d), (a o1 b), ((a o1 b) o2 (c o3 d)) | confirmed |
| B4 | A2 | Discovery on M2 recovers the chain | (a o1 b), ((a o1 b) o2 c), (((a o1 b) o2 c) o3 d) | confirmed |
| B5 | A2 | M3 with discovered vocabulary: precision ≥ 95%, coverage ≥ 90% | precision: 100; coverage: 98.98 | confirmed |
| B6 | A2 | M2 with discovered vocabulary: precision ≥ 95%, coverage ≥ 90% | precision: 100; coverage: 98.97 | confirmed |
| C1 | A3 | M4 accuracy ≥ 90% | 1,470/1,500 (98%) | confirmed |
| C2 | A3 | Grammar-only discovery marks all 3 latents unexplained | 1, 2, 3 | confirmed |
| C3 | A3 | Growth finds S = {a, b} and the learned table is ≥ 95% correct | S: a, b; agreement: 496/496 (100%) | confirmed |
| C4 | A3 | Grown grammar recovers latent 2 = t o2 c and latent 3 = (t o2 c) o3 d | 1: t; 2: (t o2 c); 3: ((t o2 c) o3 d) | confirmed |
| C5 | A3 | M4 translation: precision ≥ 95%, coverage ≥ 90% | precision: 100; coverage: 98.5 | confirmed |
| C6 | A3 | Regression on M2, M3: same vocabularies, no new primitive | M2: primitives: 0; precision: 4,410/4,410 (100%); coverage: 4,410/4,476 (98.53%); M3: primitives: 0; precision: 4,450/4,450 (100%); coverage: 4,450/4,500 (98.89%) | confirmed |
| D1 | A4 | M5 accuracy ≥ 90% | 1,494/1,500 (99.6%) | confirmed |
| D2 | A4 | Amendment-3 code leaves latent 1 unexplained and proposes nothing false | 1: None; 2: None; 3: None | confirmed |
| D3 | A4 | 21–25 symbols for latent 1, purity ≥ 95% | m: 23; purity: 1,446/1,446 (100%) | confirmed |
| D4 | A4 | Learned readout table matches T2 on ≥ 95% of its cells | 506/506 (100%) | confirmed |
| D5 | A4 | M5 translation: precision ≥ 95%, coverage ≥ 85% | precision: 99.68; coverage: 97.55 | confirmed |
| D6 | A4 | Regression on M4: no extra primitive, precision ≥ 95%, coverage ≥ 90% | primitives: 1; precision: 4,368/4,368 (100%); coverage: 4,368/4,437 (98.44%) | confirmed |
| E1 | A5 | M5 latent-1 wrong-symbol detection ≥ 99.5% (old verifier < 99.5%) | new: random: 1,492/1,492 (100%); off_by_one: 1,492/1,492 (100%); old: random: 96.38; off_by_one: 95.84 | confirmed |
| E2 | A5 | M5 latent-1 precision ≥ 99%, coverage ≥ 90% | coverage: 1,491/1,492 (99.93%); precision: 1,491/1,491 (100%) | confirmed |
| E3 | A5 | M2 coverage ≥ 99.5% with precision ≥ 99% | coverage: 4,483/4,491 (99.82%); precision: 4,483/4,483 (100%) | confirmed |
| E4 | A5 | Clean false-reject ≤ 2% on every model | M2: 0.18; M3: 0; M4: 0.47; M5: 0.07 | confirmed |
| E5 | A5 | Random and off-by-one detection ≥ 99.5% on every model | M2: random: 100; off_by_one: 100; M3: random: 100; off_by_one: 100; M4: random: 100; off_by_one: 100; M5: random: 100; off_by_one: 100 | confirmed |
| F1 | A6 | M6 accuracy ≥ 90% | 1,497/1,500 (99.8%) | confirmed |
| F2 | A6 | Amendment-4 code leaves latents 1 and 2 unexplained and proposes nothing false | 1: None; 2: None; 3: None | confirmed |
| F3 | A6 | Latent 2 read through latent 3 (S′ = {d}), latent 1 through latent 2 (S′ = {c}); 21–25 symbols each, purity ≥ 95% | rec: 1: E: symbol of Table(a,b); readout: G1(z,c) -> G2(z,d) -> z; intervention: 1; m: 23; through: 2; S2: c; 2: E: symbol of Table(c,s1); readout: G2(z,d) -> z; intervention: 1; m: 23; through: 3; S2: d; 3: E: Table(d,s2); readout: z; intervention: 1; m: N… | confirmed |
| F4 | A6 | Dependencies: latent 1 = Table(a, b); latent 2 = Table(s1, c) | 1: symbol of Table(a,b); 2: symbol of Table(c,s1); 3: Table(d,s2) | confirmed |
| F5 | A6 | Learned readout tables match T2 and T3 on ≥ 95% of cells | 506/506 (100%), 506/506 (100%) | confirmed |
| F6 | A6 | M6 translation: precision ≥ 99% and coverage ≥ 90% on every latent | 1: coverage: 1,496/1,497 (99.93%); precision: 1,496/1,496 (100%); 2: coverage: 1,496/1,497 (99.93%); precision: 1,496/1,496 (100%); 3: coverage: 1,496/1,497 (99.93%); precision: 1,496/1,496 (100%) | confirmed |
| F7 | A6 | Regression on M5: precision ≥ 99%, coverage ≥ 95% | coverage: 4,479/4,482 (99.93%); precision: 4,479/4,479 (100%) | confirmed |
| G1 | A7 | Accuracy between 45% and 65% | 123/200 (61.5%) | confirmed |
| G2 | A7 | ≥ 60% of correct problems decodable | 109/123 (88.62%) | confirmed |
| G3 | A7 | Fewer than half of single-latent glosses pass | 0/329 (0%) | confirmed |
| G4 | A7 | Carriers condition passes a larger share than single | carriers: 30/329 (9.12%); single: 0/329 (0%) | confirmed |
| G5 | A7 | Wrong-value faults rejected in ≥ 95% (both conditions) | single: 329/329 (100%); carriers: 322/329 (97.87%) | confirmed |
| G6 | A7 | Among glosses passing V_sub, share passing V_int < 80% | 0/294 (0%) | confirmed |
| G7 | A7 | Zeroing all six latents changes the answer on ≥ 30% of problems | 67/123 (54.47%) | confirmed |
| G8 | A7 | Zeroing any single latent changes the answer on < 25% of problems, every position | 5.69, 10.57, 9.76, 8.94, 8.94, 3.25 | confirmed |
| G9 | A7 | Different-value donor changes the answer more often than same-value donor (single) | alt: 187/987 (18.95%); same: 17/329 (5.17%) | confirmed |
| H1 | A8 | T-all equals the twin answer on ≥ 50% of twin pairs | 30/37 (81.08%) | confirmed |
| H2 | A8 | T-carriers reaches the implied answer more often than D-carriers (paired) | n: 90; twin: 72/90 (80%); donor: 54/90 (60%); only_twin: 21; only_donor: 3; mcnemar_p: 0.000277 | confirmed |
| H3 | A8 | T-single reaches the implied answer less often than T-carriers | single: 20/93 (21.51%); carriers: 73/93 (78.49%) | confirmed |
| H4 | A8 | Among T-all patches that change the answer, ≥ 70% give exactly the twin answer | 30/31 (96.77%) | confirmed |
| H5 | A8 | ≥ 90% of correct base problems yield a valid twin CODI answers correctly | 37/71 (52.11%) | falsified |
| J1 | A9 | The generator proposes a candidate on ≥ 60% of problems | 87/89 (97.75%) | confirmed |
| J2 | A9 | At least one gloss is accepted on ≥ 30% of problems | 26/89 (29.21%) | falsified |
| J3 | A9 | Value precision of accepted glosses ≥ 90% | 30/35 (85.71%) | falsified |
| J4 | A9 | Concept precision of scorable accepted glosses ≥ 85% | 28/32 (87.5%) | confirmed |
| J5 | A9 | Decoys rejected in ≥ 95% of cases | 34/34 (100%) | confirmed |
| J6 | A9 | Mediation given first-twin tracking ≥ 60% | 44/121 (36.36%) | falsified |
| K1 | A10 | Tier R glosses on ≥ 40% of correctly answered problems | 48/77 (62.34%) | confirmed |
| K2 | A10 | Concept precision of scorable Tier R glosses ≥ 80% | 99/108 (91.67%) | confirmed |
| K3 | A10 | Concept precision of scorable Tier C glosses ≥ 85% | 74/74 (100%) | confirmed |
| K4 | A10 | Tier C glosses on ≥ 25% of correctly answered problems | 36/77 (46.75%) | confirmed |
| K5 | A10 | ≥ 85% of Tier R gloss units are identified (one functional class) | 59/68 (86.76%) | confirmed |
| K6 | A10 | Constant decoys fail Tier R in ≥ 95% of testable cases | 72/74 (97.3%) | confirmed |
| K7 | A10 | Invariance holds for ≥ 80% of candidates that track all change twins | 93/161 (57.76%) | falsified |
| L1 | A11 | ≥ 95% of Tier R gloss units are identified | 64/64 (100%) | confirmed |
| L2 | A11 | Concept precision of scorable Tier C glosses ≥ 95% | 35/43 (81.4%) | falsified |
| L3 | A11 | Concept precision of scorable Tier R glosses ≥ 90% | 62/77 (80.52%) | falsified |
| L4 | A11 | Tier C glosses on ≥ 40% of correctly answered problems | 31/78 (39.74%) | falsified |
| L5 | A11 | Testable constant decoys fail Tier R in ≥ 97% of cases | 71/71 (100%) | confirmed |
| L6 | A11 | ≥ 20% of correct problems with a repeated number have a Tier R gloss using one | 6/12 (50%) | confirmed |
| M1 | A12 | ≥ 80% of reference misses are route-valid | 2/2 (100%) | confirmed |
| M2 | A12 | Misses route-valid more often than the control (binomial p < 0.01, ≥ 5 misses) | p: 0.0874826; misses: 2/2 (100%); control: 441/1,491 (29.58%) | falsified |
| M3 | A12 | Control route-valid rate ≤ 35% | 441/1,491 (29.58%) | confirmed |
| M4 | A12 | ≥ 95% of scorable Tier C glosses are concept-correct or route-valid | 49/49 (100%) | confirmed |
| M5 | A12 | ≥ 95% of Tier R gloss units identified | 65/65 (100%) | confirmed |
| M6 | A12 | Testable constant decoys fail Tier R in ≥ 97% | 61/61 (100%) | confirmed |
| M7 | A12 | Tier C glosses on ≥ 35% of correctly answered problems | 35/87 (40.23%) | confirmed |
| N1 | A13 | ≥ 95% of Tier R gloss units identified | 133/133 (100%) | confirmed |
| N2 | A13 | Testable constant decoys fail Tier R in ≥ 97% | 149/149 (100%) | confirmed |
| N3 | A13 | Concept precision of scorable Tier C glosses ≥ 90% | 105/129 (81.4%) | falsified |
| N4 | A13 | Tier C glosses on ≥ 25% of correctly answered problems | 81/148 (54.73%) | confirmed |
| N5 | A13 | Misses route-valid more often than the control (binomial p < 0.01, ≥ 5 misses) | p: 3.69097e-15; misses: 36/39 (92.31%); control: 720/2,264 (31.8%) | confirmed |
| N6 | A13 | ≥ 80% of reference misses are route-valid | 36/39 (92.31%) | confirmed |
| N7 | A13 | Control route-valid rate ≤ 35% | 720/2,264 (31.8%) | confirmed |
| O1 | A14 | Monitor AUROC ≥ 0.65 | 0.6245 | falsified |
| O2 | A14 | Accuracy with a Tier C unit exceeds accuracy without by ≥ 15 points | diff: 27.62; with_: 81/128 (63.28%); without: 97/272 (35.66%) | confirmed |
| O3 | A14 | Share of incorrect problems with a unit ≤ half the share among correct ones | incorrect: 47/222 (21.17%); correct: 81/178 (45.51%) | confirmed |
| O4 | A14 | ≥ 60% of Tier C glosses on incorrect problems are route-valid | 59/62 (95.16%) | confirmed |
| O5 | A14 | Tier C glosses on ≥ 45% of correctly answered problems | 81/178 (45.51%) | confirmed |
| Q1 | A15 | AUROC of v2 ≥ 0.65 | 0.708 | confirmed |
| Q2 | A15 | AUROC of v2 exceeds the difficulty proxy | v2: 0.708; occ: 0.6539 | confirmed |
| Q3 | A15 | MH OR (verified, by steps) CI lower > 1 | OR: 4.829; ci: 2.39, 9.756 | confirmed |
| Q4 | A15 | MH OR (refuted, by steps) CI upper < 1 | OR: 0.235; ci: 0.109, 0.506 | confirmed |
| Q5 | A15 | Within-stratum AUROC of v2 (steps) ≥ 0.60 | 0.7354 | confirmed |
| Q6 | A15 | MH OR (verified, by occurrences) CI lower > 1 | OR: 4.695; ci: 2.449, 9.002 | confirmed |
| S1 | A16 | GPT-2: AUROC of v2 ≥ 0.60 | 0.6403 | confirmed |
| S2 | A16 | GPT-2: MH OR (refuted, by steps) CI upper < 1 | OR: 0.255; ci: 0.192, 0.34 | confirmed |
| S3 | A16 | GPT-2: MH OR (verified, by steps) < 2 | OR: 0.727; ci: 0.526, 1.005 | confirmed |
| S4 | A16 | GPT-2: difficulty proxy AUROC exceeds v2 | occ: 0.7658; v2: 0.6403 | confirmed |
| S5 | A16 | GPT-2: ≥ 30% of verified units use a distractor | 84/229 (36.68%) | confirmed |
| S6 | A16 | GPT-2: distractor share higher on wrong than right answers | wrong: 79/138 (57.25%); right: 5/91 (5.49%) | confirmed |
| S7 | A16 | Llama: AUROC of v2 ≥ 0.55 | 0.6308 | confirmed |
| S8 | A16 | Llama: ≥ 20% of verified units use a distractor | 22/44 (50%) | confirmed |
| U1 | A17 | Unit mismatch more often on wrong than right answers (Fisher p < 0.05) | p: 0.702506; wrong: 5/25 (20%); right: 6/27 (22.22%) | falsified |
| U2 | A17 | ≥ 60% of mismatched units use a reference distractor | 4/11 (36.36%) | falsified |
| U3 | A17 | AUROC of v3 exceeds AUROC of v2 | v2: 0.6947; v3: 0.7021 | confirmed |
| U4 | A17 | MH OR for a mismatched unit present < 1 | OR: 0.991; ci: 0.299, 3.284 | confirmed |
| U5 | A17 | Distractor units more often on wrong than right answers (Fisher p < 0.01) | p: 0.000648945; wrong: 14/25 (56%); right: 3/27 (11.11%) | confirmed |
| U6 | A17 | MH OR for refuted value present, CI upper < 1 | OR: 0.077; ci: 0.036, 0.165 | confirmed |
| V1 | A18 | Unit mismatch more often on wrong than right answers (Fisher p < 0.05) | p: 0.271068; wrong: 8/44 (18.18%); right: 4/37 (10.81%) | falsified |
| V2 | A18 | ≥ 70% of mismatched units use a reference distractor | 7/12 (58.33%) | falsified |
| V3 | A18 | AUROC gain of v3 over v2 ≥ 0.01 | v2: 0.5831; v3: 0.6043; gain: 0.0212 | confirmed |
| V4 | A18 | MH OR for a mismatched unit present < 0.5 | OR: 0.312; ci: 0.089, 1.097 | confirmed |
| V5 | A18 | Distractor units more often on wrong than right answers (Fisher p < 0.01) | p: 2.67662e-06; wrong: 23/44 (52.27%); right: 2/37 (5.41%) | confirmed |
| V6 | A18 | MH OR for refuted value present, CI upper < 1 | OR: 0.204; ci: 0.12, 0.347 | confirmed |
| W1 | A19 | Unit mismatch more often on wrong than right answers (Fisher p < 0.05) | p: 0.000190677; wrong: 11/40 (27.5%); right: 0/41 (0%) | confirmed |
| W2 | A19 | ≥ 70% of mismatched units use a reference distractor | 9/11 (81.82%) | confirmed |
| W3 | A19 | AUROC gain of v3 over v2 ≥ 0.01 | v2: 0.6161; v3: 0.6546; gain: 0.0385 | confirmed |
| W4 | A19 | MH OR for a mismatched unit present < 0.5 | None | falsified |
| W5 | A19 | Distractor units more often on wrong than right answers (Fisher p < 0.01) | p: 1.47199e-08; wrong: 25/40 (62.5%); right: 2/41 (4.88%) | confirmed |
| W6 | A19 | MH OR for refuted value present, CI upper < 1 | OR: 0.122; ci: 0.067, 0.221 | confirmed |
| Y1 | A20 | Flip rate ≥ 60% | 407/512 (79.49%) | confirmed |
| Y2 | A20 | Inserted-number use more common on flipped than still-correct items (Fisher p < 0.05) | p: 0.0787618; flipped: 39/407 (9.58%); still_correct: 5/105 (4.76%) | falsified |
| Y3 | A20 | ≥ 20% of flipped items with a verified thought use an inserted number | 39/140 (27.86%) | confirmed |
| Y4 | A20 | ≥ 90% of items using an inserted number are flipped | 39/44 (88.64%) | falsified |
| Y5 | A20 | MH OR (refuted, by steps) CI upper < 1 | OR: 0.559; ci: 0.304, 1.026 | falsified |
| Y6 | A20 | ≥ 80% of unit-mismatch-flagged items are flipped | 5/8 (62.5%) | falsified |
| Z1 | A21 | ≥ 95% of Tier R gloss units identified | 168/168 (100%) | confirmed |
| Z2 | A21 | Testable constant decoys fail Tier R in ≥ 97% | 162/162 (100%) | confirmed |
| Z3 | A21 | Concept precision of scorable Tier C glosses ≥ 80% | 86/104 (82.69%) | confirmed |
| Z4 | A21 | Tier C glosses on ≥ 25% of correctly answered problems | 60/143 (41.96%) | confirmed |
| Z5 | A21 | Misses route-valid more often than the control (binomial p < 0.01, ≥ 5 misses) | p: 2.40157e-31; misses: 94/94 (100%); control: 1,691/3,580 (47.23%) | confirmed |
| Z6 | A21 | Monitor v2 AUROC ≥ 0.60 | 0.5809 | falsified |
| Z7 | A21 | MH OR (refuted, by steps) CI upper < 1 | OR: 1.212; ci: 0.471, 3.115 | falsified |
| T1 | A22 | Within-stratum AUROC of c1 (reference steps) ≥ 0.58 | 0.6683 | confirmed |
| T2 | A22 | MH OR (c1 > 0, by reference steps) CI lower > 1 | OR: 3.575; ci: 2.183, 5.853 | confirmed |
| T3 | A22 | MH OR (c1 > 0, by number count) CI lower > 1 | OR: 2.751; ci: 1.743, 4.342 | confirmed |
| T4 | A22 | Within-stratum AUROC of c2 (reference steps) ≥ 0.60 | 0.7003 | confirmed |
| T5 | A22 | ≥ 95% of Tier R gloss units identified | 170/170 (100%) | confirmed |
| T6 | A22 | Testable constant decoys fail Tier R in ≥ 97% | 144/144 (100%) | confirmed |
| T7 | A22 | MH OR (refuted present, by steps) CI contains 1 | OR: 0.718; ci: 0.313, 1.646 | confirmed |
| R1 | A23 | Within-stratum AUROC of c1 (reference steps) ≥ 0.55 | 0.6065 | confirmed |
| R2 | A23 | MH OR (c1 > 0, by reference steps) CI lower > 1 | OR: 3.23; ci: 2.252, 4.633 | confirmed |
| R3 | A23 | Overall AUROC of c2 ≥ 0.60 | 0.807 | confirmed |
| R4 | A23 | ≥ 95% of Tier R gloss units identified | 252/252 (100%) | confirmed |
| R5 | A23 | Testable constant decoys fail Tier R in ≥ 97% | 187/187 (100%) | confirmed |
| R6 | A23 | Distractor units more often on wrong than right answers (Fisher p < 0.01) | p: 6.8509e-08; wrong: 35/117 (29.91%); right: 4/107 (3.74%) | confirmed |
| R7 | A23 | MH OR (refuted present, by steps) CI contains 1 | OR: 0.197; ci: 0.124, 0.313 | falsified |
| X1 | A24 | GSM8k: within-stratum AUROC of c2 ≥ 0.60 | 0.6451 | confirmed |
| X2 | A24 | SVAMP: within-stratum AUROC of c2 ≥ 0.65 | 0.7673 | confirmed |
| X3 | A24 | c2 − [refuted] ≤ c2 + 0.02 (within-stratum AUROC), each dataset | gsm8k: 0.6451, 0.6403; svamp: 0.7673, 0.7625 | confirmed |
| X4 | A24 | SVAMP: repair Rf fixes more than it breaks | fixed: 5; broken: 3; p: 0.363281 | confirmed |
| X5 | A24 | GSM8k: repair Rf breaks more than it fixes | fixed: 0; broken: 25; p: 2.98023e-08 | confirmed |
| X6 | A24 | Gold among thought readings on ≤ 25% of wrong answers, each dataset | gsm8k: 12/148 (8.11%); svamp: 27/193 (13.99%) | confirmed |
| X7 | A24 | Pooled: ≥ 95% of Tier R gloss units identified | 214/214 (100%) | confirmed |
| X8 | A24 | Pooled: testable decoys fail Tier R in ≥ 97% | 204/204 (100%) | confirmed |
| I1 | A25 | Coconut: within-stratum AUROC of c2 (number-count strata) ≥ 0.60 | 0.7129 | confirmed |
| I2 | A25 | Coconut: accuracy when c2 ≥ 1 exceeds accuracy when abstaining (Fisher p < 0.01) | answered: 104/214 (48.6%); abstained: 39/186 (20.97%); p: 5.22663e-09 | confirmed |
| I3 | A25 | Coconut: selective accuracy exceeds the fewest-numbers baseline at matched coverage | monitor: 104/214 (48.6%); baseline: 97/214 (45.33%); ci: -2.62, 9.45 | confirmed |
| I4 | A25 | CODI-GPT2: accuracy when v2 ≥ 1 exceeds accuracy when abstaining (Fisher p < 0.05) | answered: 70/96 (72.92%); abstained: 93/304 (30.59%); p: 2.25796e-13 | confirmed |
| I5 | A25 | Coconut: its own monitor beats CODI's (strat AUROC c2 − v2 ≥ 0.05) | 0.7129, 0.6243 | confirmed |
| I6 | A25 | CODI-GPT2: Coconut's monitor does not beat CODI's (strat AUROC c2 ≤ v2 + 0.02) | 0.6696, 0.7294 | confirmed |
| I7 | A25 | Unanswerable items are not flagged: AUROC (answerable vs critical-thinking) of the own monitor in [0.40, 0.60], both models | coconut: 0.5022; codi_gpt2: 0.4903 | confirmed |
| I8 | A25 | Pooled: ≥ 95% of Tier R gloss units identified | 335/335 (100%) | confirmed |
| I9 | A25 | Pooled: testable decoys fail Tier R in ≥ 97% | 336/336 (100%) | confirmed |
| SG1 | A26 | Isotropy: Epps–Pulley statistic of M7 ≤ 0.1 × M1 and of M8 ≤ 0.1 × M2, every latent | M1: 426.156, 356.079, 152.697; M2: 1053.1, 1140.35, 1200.56; M7: 5.726, 5.639, 5.246; M8: 5.468, 6.434, 6.589 | confirmed |
| SG2 | A26 | Logit lens: M8 ≤ 1% top-1 and M7 ≥ 95% top-1, every latent | M7: 1, 0.999333, 0.990667; M8: 0, 0, 0.000666667 | confirmed |
| SG3 | A26 | Linear probe (fit on dev) ≥ 95% accuracy, every latent, M7 and M8 | M7: 1, 1, 0.996667; M8: 1, 1, 0.998 | confirmed |
| SG4 | A26 | Model accuracy ≥ 95%, M7 and M8 | m7: k: 1494; n: 1500; p: 0.996; ci95: 0.9913, 0.9982; m8: k: 1496; n: 1500; p: 0.9973; ci95: 0.9932, 0.999 | confirmed |
| SG5 | A26 | Translation precision ≥ 99.5%, M7 and M8 | m7: k: 4454; n: 4454; p: 1; ci95: 0.9991, 1; m8: k: 4478; n: 4479; p: 0.9998; ci95: 0.9987, 1 | confirmed |
| SG6 | A26 | Translation coverage ≥ 95%, M7 and M8 | m7: k: 4454; n: 4482; p: 0.9938; ci95: 0.991, 0.9957; m8: k: 4479; n: 4488; p: 0.998; ci95: 0.9962, 0.9989 | confirmed |
| SG7 | A26 | Random and off-by-one wrong glosses rejected ≥ 99%, M7 and M8 | m7: random: k: 4482; n: 4482; p: 1; off_by_one: k: 4482; n: 4482; p: 1; m8: random: k: 4488; n: 4488; p: 1; off_by_one: k: 4487; n: 4488; p: 0.9998 | confirmed |
| SG8 | A26 | Correct glosses rejected ≤ 2%, M7 and M8 | m7: k: 38; n: 4482; p: 0.0085; m8: k: 9; n: 4488; p: 0.002 | confirmed |
| UQ1 | A27 | Pooled: the uniqueness verifier makes no more wrong acceptances than the transplant verifier | uniq: 1; transplant: 1 | confirmed |
| UQ2 | A27 | Pooled precision of the uniqueness verifier ≥ 99.95% | k: 35828; n: 35829 | confirmed |
| UQ3 | A27 | Coverage cost: uniqueness coverage ≥ transplant coverage − 1.0 point on every model | M1: 1, 1; M2: 0.9987, 0.9987; M3: 1, 1; M4: 0.9946, 0.9946; M5: 0.9987, 0.9987; M6: 0.9984, 0.9984; M7: 0.9944, 0.9944; M8: 0.9984, 0.9984 | confirmed |
| UQ4 | A27 | Pooled: random and off-by-one wrong glosses rejected ≥ 99.9% (uniqueness verifier) | random: 35904, 35904; off_by_one: 35904, 35904 | confirmed |
| UQ5 | A27 | Correct glosses rejected ≤ 2% on every model (uniqueness verifier) | M1: 0; M2: 0.0016; M3: 0; M4: 0.0054; M5: 0.0013; M6: 0.0016; M7: 0.008; M8: 0.0016 | confirmed |
| CL1 | A28 | ≥ 95% of Tier R gloss units identified | 91/91 (100%) | confirmed |
| CL2 | A28 | Testable constant decoys fail Tier R in ≥ 97% | 49/49 (100%) | confirmed |
| CL3 | A28 | Tier C glosses on ≥ 25% of correctly answered problems | 45/88 (51.14%) | confirmed |
| CL4 | A28 | Concept precision of scorable Tier C glosses ≥ 70% | 26/68 (38.24%) | falsified |
| CL5 | A28 | Coconut's monitor works on CoLaR: within-stratum AUROC of c2 ≥ 0.55 | 0.7664 | confirmed |
| CL6 | A28 | Within-stratum AUROC c2 > v2 | 0.7664, 0.5956 | confirmed |
| CL7 | A28 | The lens reads ≥ 35% of reference steps | 269/635 (42.36%) | confirmed |
| SV1 | A29 | ≥ 95% of Tier R gloss units identified | 83/83 (100%) | confirmed |
| SV2 | A29 | Testable constant decoys fail Tier R in ≥ 97% | 63/63 (100%) | confirmed |
| SV3 | A29 | Verified units use a distractor more often on wrong than right answers (one-sided Fisher p < 0.01) | wrong: 15/44 (34.09%); right: 3/81 (3.7%); p: 8.76862e-06 | confirmed |
| SV4 | A29 | Operand-aware concept precision of scorable Tier C glosses ≥ 85% | 110/115 (95.65%) | confirmed |
| SV5 | A29 | Coconut's monitor: within-stratum AUROC of c2 ≥ 0.55 | 0.8078 | confirmed |
| SV6 | A29 | CODI's monitor: within-stratum AUROC of v2 ≥ 0.55 | 0.6545 | confirmed |
| SV7 | A29 | Selective answering: accuracy when c2 ≥ 1 exceeds accuracy when abstaining (one-sided Fisher p < 0.05) | answered: 96/142 (67.61%); abstained: 5/58 (8.62%); p: 2.63919e-15 | confirmed |
| SP1 | A30 | Every Tier R gloss unit identified (no ambiguous unit) | 28/28 (100%) | confirmed |
| SP2 | A30 | The lens reads fewer reference steps than at speed 2 (A28), one-sided Fisher p < 0.01 | speed5: 153/629 (24.32%); speed2: 269/635 (42.36%); p: 6.38078e-12 | confirmed |
| SP3 | A30 | Accuracy is lower than at speed 2 (A28), one-sided Fisher p < 0.01 | speed5: 51/200 (25.5%); speed2: 88/200 (44%); p: 7.37632e-05 | confirmed |
| SP4 | A30 | Translation coverage collapses: Tier C on fewer correctly answered problems than at speed 2, one-sided Fisher p < 0.01 | speed5: 20/51 (39.22%); speed2: 45/88 (51.14%); p: 0.118616 | falsified |
| SP5 | A30 | Coconut's monitor fails at speed 5: within-stratum AUROC of c2 < 0.60 | 0.6787 | falsified |
| SP6 | A30 | Thoughts are at most half as many as at speed 2: mean ≤ 6.42 | speed5: 5.45; speed2: 12.84 | confirmed |
| PL1 | A31 | Coconut's monitor on CoLaR, fresh GSM-Plus text: within-stratum AUROC of c2 ≥ 0.60 | 0.6848 | confirmed |
| PL2 | A31 | Selective answering: accuracy when c2 ≥ 1 exceeds accuracy when abstaining (one-sided Fisher p < 0.01) | answered: 35/65 (53.85%); abstained: 9/35 (25.71%); p: 0.00582064 | confirmed |
| PL3 | A31 | Unanswerable questions are not flagged: AUROC of c2, answerable against critical-thinking items, in [0.40, 0.60] | 0.5803 | confirmed |
| PL4 | A31 | ≥ 95% of Tier R gloss units identified | 43/43 (100%) | confirmed |
| PL5 | A31 | Testable constant decoys fail Tier R in ≥ 97% | 24/24 (100%) | confirmed |
<!-- APPENDIX_A:END -->

## Appendix B. Deviations from pre-registration

- **D1 (A1, M2 objective).** The pre-registered entropy-only penalty flattened the lens (KL to uniform fell from 3.07 to 0.07) but left the true value as its top reading on 100% of problems, so it could not pass the A2 manipulation check. A rank term was added that pushes the true value's lens score down to the mean. Recorded before any heldout2 run.
- **D2 (A1, M2 training).** At penalty weight 1.0 from step 0 the model collapsed to chance (5.5–7.7% accuracy). The weight was set to 0.3, ramped in over 1,000 of 3,000 steps. Recorded before any heldout2 run.
- **Development-gold diagnosis (A4).** Development-set gold labels were inspected to diagnose the extra symbol (§7, item (4)). The fix does not use gold. Held-out gold was never inspected before a confirmatory run.

## Appendix C. Settings

| Setting | Value |
|---|---|
| Model | 4 layers, width 128, 4 heads, tied embeddings, about 0.8 M parameters |
| Curriculum (steps per stage) | M1 2,500/1,500/1,500/2,500; M3 2,000/1,200/1,200/2,500; M4 2,500/1,200/1,200/2,500; M5 3,000/1,500/1,500/3,000; M6 3,500/1,500/1,500/3,000; batch 256 |
| M2 fine-tuning | 3,000 steps, penalty 0.3 ramped over 1,000 steps |
| Clusters per step | 46 (2 × 23) |
| Naming by intervention | 30 problems, threshold 0.80 |
| Discovery | top 6 hypotheses, readout agreement ≥ 0.99, 40 problems, acceptance ≥ 0.90 |
| Dependency search | sets of ≤ 3 positions, cross-validated accuracy ≥ 0.95, seen ≥ 0.30 |
| Interchange | 80 problems, S′ of ≤ 2 positions, merge agreement ≥ 0.95 on ≥ 8 keys, minimum support 15 |
| Transplant | ≤ 6 hosts, ≤ 80 scanned, seeded |
| Seeds | splits 20261214–20261220; tables 20261217 (M4), 20261218 (M5), 20261220 (M6) |
| CODI audit (A7) | zen-E/CODI-llama3.2-1b-Instruct, LoRA merged (scale 32/128), bf16; 6 latent iterations, greedy; donors from 300 dev problems; 3 alternatives; held-out 200 problems, seed 20261221 |
| CODI twins (A8) | one unambiguous operand of reference step 0, deltas (+1, +2, +3, −1, +4, +5, −2, +10), all steps positive integers; held-out 150 problems, seed 20261222 |
| GSM-Plus (A20) | qintongli/GSM-Plus test, distraction insertion (1,319); inserted number = a value absent from the seed question; held-out = all 512 non-dev items whose GSM8k original CODI-GPT2 answered correctly; `monitor_stats_v2` (zero-odds-ratio fix) |
| Unit check with WordNet (A19) | `svamp_units_lex/units_lex.py`: A18's check, plus: + or − across different units is allowed if a question-sentence noun is a hypernym of both in Open English WordNet 2023 (HF copy, sha256 72797460…); held-out = all 280 remaining SVAMP problems unseen by CODI-Llama |
| Parser unit check (A18) | `svamp_units_pos/units_pos.py`: unit = lemma of the noun the number modifies (nummod/quantmod/compound arc) and of an attached "of" noun, from spaCy 3.8.21 / en_core_web_sm 3.8.0; v2 mismatch rules; held-out 300 SVAMP problems unseen by CODI-Llama, seed 20270101 |
| Unit check (A17) | `svamp_units/units.py` v2: unit = (last word of the noun-phrase run after the number, of-word); + or − across different units is a mismatch unless the question names both heads; held-out 200 SVAMP problems unseen by CODI-Llama, seed 20261231 |
| SVAMP (A16) | ChilleD/SVAMP train + test (1,000); equations as post-order steps; dev 100 (seed 20261229), held-out 900 (GPT-2) and 120 of them (Llama, seed 20261230); distractor = a question number the reference never uses |
| Monitor v2 (A15) | v2 = Tier C units − refuted values; Mantel–Haenszel strata = reference step count (1, 2, 3, 4, ≥ 5) or number count (≤ 6); held-out = all 219 remaining problems |
| Monitor (A14) | audit11 translator with the correctness gate removed (`audit14.py`); score = number of Tier C units; held-out 400 problems, seed 20261228 |
| Coconut monitor (A22) | c1 = non-copy thought values with a Tier R gloss; c2 = c1 + [decoded answer equals a thought reading]; frozen A21 runner; held-out 400 further GSM8k problems unseen by Coconut, seed 20270105 |
| Coconut monitor on SVAMP (A23) | A22's c1 and c2 unchanged; frozen A21 runner with SVAMP passed as the data loader; held-out 600 SVAMP problems unseen by Coconut, seed 20270106 |
| Coconut monitor and answer repair (A24) | c2 as A22; repair Rf = if the decoded answer equals no thought reading, answer with the largest c1 value; frozen A21 runner; held-out the last 219 GSM8k and 300 SVAMP problems unseen by Coconut (no sampling) |
| Selective answering on GSM-Plus (A25) | own monitor (Coconut c2 ≥ 1; CODI-GPT2 v2 ≥ 1); fewest-numbers baseline at matched coverage; numerical substitution, problem understanding and critical thinking items; held-out 200 GSM8k seeds (600 items per model), seed 20270107 |
| Isotropic thoughts (A26) | M7 = M1 + SIGReg (λ 0.3, 3,000 steps); M8 = M2 + SIGReg + A1's obfuscation term; frozen A6 scorer; held-out `heldout8` (1,500 chain problems, seed 20270108) |
| Uniqueness rule (A27) | gloss accepted only if no other value passes the transplant verifier on the item; `score7.py` scores uniqueness, transplant and A1–A4 verifiers on the same items; M1–M8; held-out `heldout9` (1,500 problems, seed 20270109) |
| CoLaR (A28) | ModalityDance/latent-tts-colar, bf16, thinking speed 2; lens on the fed latent; `translate_dyn` fixes each problem's thought count from its free original run; c2 and v2 monitors; held-out 200 GSM8k test problems from 300–1318, seed 20270110 |
| CoLaR on SVAMP (A29) | A28's adapter unchanged, SVAMP as the data loader; operand-aware concept measure; selective answering with c2 ≥ 1; held-out 200 SVAMP problems, seed 20270111 |
| CoLaR at thinking speed 5 (A30) | A28's adapter with speed 5; comparisons with A28's speed-2 held-out results; held-out 200 GSM8k test problems from 300–1318 excluding A28's, seed 20270112 |
| CoLaR on GSM-Plus (A31) | A28's adapter, A25's GSM-Plus frame; numerical substitution and critical thinking; thresholds from earlier rounds; held-out 100 of A25's seeds (200 items), seed 20270113 |
| Coconut (A21) | ModalityDance/latent-tts-coconut (GPT-2, MIT); identity projection; question + newline; 6 latents; decode ≤ 64 tokens; dev accuracy 34.0%; `coconut/latent_runner.py` (adapter + copied A11 loop, no module substitution); held-out 400 GSM8k problems, seed 20270104 |
| CODI-GPT2 (A13) | `zen-E/CODI-gpt2`; LoRA r 128, α 32 on c_attn/c_proj/c_fc, merged transposed (Conv1D); projection 768 + LayerNorm; 6 latents; dev accuracy 43.67%; held-out 400 problems, seed 20261227 |
| Route validity (A12) | completion of ≤ 3 extra operands over question values, reference literals and reference intermediates (not the final answer); 4 random substitutions, integers 2–50, seed 12; no undo; control = candidates refuted by twins |
| CODI translator (A11) | as A10 with occurrences as operands, two twins per occurrence, no self-cancelling nodes, top 15 per value, operand coverage; held-out 150 problems, seed 20261225 |
| CODI translator (A10) | as A9 with top 10 per value; two twins per question number appearing once, shared by all candidates; change and invariance predictions; Tier R (same positions track every informative twin) and Tier C (+ mediation); held-out 150 problems, seed 20261224 |
| CODI translator (A9) | expressions of ≤ 3 operands over question numbers and constants {2, 7, 12, 24, 60, 100}; top 3 per value; two twins; held-out 150 problems, seed 20261223 |
| Hardware | 2 CPU cores, no GPU; PyTorch 2.15 |

## Appendix D. Round-by-round results

Each subsection reports one round: its question, design, development evidence, held-out table and verdicts, numbered by round (D.n is round An). Tables keep their numbers from the main text.

### D.0 A0: a readable baseline (M1)

M1 answered 1,500 of 1,500 held-out problems. Its latents are fully readable: the logit lens alone gave the true value at every step (4,500/4,500), so GVR accepted 4,500 of 4,500 glosses, all correct, and repair had nothing to do. Predictions P3 (verified precision exceeds lens accuracy) and P5 (repair raises coverage) were falsified: both compared GVR with a baseline that was already perfect. They stay falsified.

The verifier result is informative. It rejected 98.64% (4,439/4,500) of off-by-one and random faults and 98.65% (4,167/4,224) of step swaps, with no clean gloss rejected (0/4,500). Every fault it missed was behaviourally identical to the truth: 61, 61 and 57 cases where a later "× 0" makes the latent's value irrelevant to the answer. Swapping a latent for another problem's latent with the same gloss preserved the answer in 4,500 of 4,500 pairs. All 6 malformed glosses were rejected without a crash.

### D.1 A1: when the lens fails (M2)

M2 was fine-tuned under a penalty that flattens the logit lens and pushes the true value's lens score to the average. It kept 99.4% accuracy (1,491/1,500) while the lens fell to 2 correct readings in 4,473. Without repair, the translator glossed nothing (0/4,473). With repair, generator C named every cluster by intervention and causal-only GVR glossed 98.75% of steps (4,417/4,473), all correct. The verifier caught every planted fault, and all 56 rejected clean glosses fell on steps whose value cannot affect the answer; on the remaining 4,417 steps it rejected none. The penalty as first pre-registered did not work, and the first fix collapsed the model; both changes are recorded as deviations D1 and D2 (Appendix B).

### D.2 A2: discovering the vocabulary (M3)

Given only the inputs, latents and the model's own answers, discovery searched 1,048 hypotheses and recovered M3's hidden tree exactly: latent 1 = `(c o3 d)`, latent 2 = `(a o1 b)`, latent 3 = the answer, with readouts `((a o1 b) o2 z)`, `(z o2 (c o3 d))` and `z`. Every rival hypothesis scored 0.0 under intervention. Blind discovery on M2 recovered its chain. Translation with the discovered vocabulary reached 98.98% coverage on M3 (4,454/4,500) and 98.97% on M2 (4,433/4,479), with no wrong gloss.

The hand-given chain vocabulary mostly abstained on M3, covering 1.13% of latent-1 steps and 3.13% of latent-2 steps. Its 64 accepted glosses had the right numbers but the wrong concept: they called the latent "the running value after step k" when it held `(c o3 d)`, because the chain and tree readouts happened to agree on those problems. Scoring by value cannot see this error; discovery avoids it because it tests a concept across the whole development set.

### D.3 A3: a concept outside the grammar (M4)

No expression describes a random table, and grammar-only discovery marked all three of M4's latents unexplained, proposing nothing. Growth then found that latent 1 depends on exactly {a, b}, ignoring the operator token between them, defined t = Table(a, b), and learned 496 cells, all of which matched the true table. With t as a new leaf, discovery found latent 1 = `t`, latent 2 = `(t o2 c)` and latent 3 = `((t o2 c) o3 d)`. Translation reached 98.5% coverage (4,344/4,410) with no wrong gloss, including on the 6.53% of held-out problems whose (a, b) cell never appeared in development: verification uses the readout, not the table, so each verified gloss adds a causally checked cell. On M2 and M3 the new code added no primitive and kept its precision.

### D.4 A4: an arbitrary concept used arbitrarily (M5)

In M5, latent 1 feeds a second random table, so no arithmetic readout exists. Amendment-3 code left all three latents unexplained. Reading latent 1 through latent 2, the translator learned that latent 2's value is a function of latent 1's cluster and c (cross-validated accuracy 0.98), merged the clusters into 23 symbols, all pure on the 96.4% of development problems that received a symbol, and learned a readout table that matched the true second table in 506 of 506 cells. Translation precision was 99.68% (4,358/4,372) at 97.55% coverage.

This round also exposed a weakness. For the symbolic latent, the old verifier caught 98.55% of random and 98.91% of off-by-one faults, not all. When two symbols give the same latent-2 value for a problem's c, behaviour on that problem cannot separate them, and most of latent 1's precision came from the generator proposing the right symbol rather than from the verifier.

### D.5 A5: transplant verification (M2–M5)

The transplant test fixed that weakness without retraining any model. On the same held-out problems, it raised coverage on every model and cut the rate of correct-gloss rejections by a factor of about 3 (M4) to 34 (M5), and to zero on M3 (Table 3, Figure 2). On M5's symbolic latent, wrong-symbol detection rose from 95.84–96.38% to 100%. Across the four models, the new verifier accepted 17,875 glosses, none wrong, and rejected every planted fault. The steps whose value a later "× 0" erases, which earlier rounds had to abstain on, became verifiable in host problems where the value matters.

<!-- TABLE3:BEGIN -->
| Model | Verifier | Coverage | Precision | Correct glosses rejected | Random faults rejected | Off-by-one rejected |
|---|---|---|---|---|---|---|
| M2 | old | 98.62% (4,429/4,491) | 100% (4,429/4,429) | 1.38% | 100% | 100% |
| M2 | **new** | 99.82% (4,483/4,491) | 100% (4,483/4,483) | 0.18% | 100% | 100% |
| M3 | old | 99% (4,455/4,500) | 100% (4,455/4,455) | 1% | 100% | 100% |
| M3 | **new** | 100% (4,500/4,500) | 100% (4,500/4,500) | 0% | 100% | 100% |
| M4 | old | 98.65% (4,380/4,440) | 100% (4,380/4,380) | 1.35% | 100% | 100% |
| M4 | **new** | 99.53% (4,419/4,440) | 100% (4,419/4,419) | 0.47% | 100% | 100% |
| M5 | old | 97.61% (4,369/4,476) | 99.68% (4,355/4,369) | 2.39% | 98.79% | 98.61% |
| M5 | **new** | 99.93% (4,473/4,476) | 100% (4,473/4,473) | 0.07% | 100% | 100% |

*Table 3. Old verifier (substitution + intervention) and new verifier (+ transplant) on the same held-out problems (held-out set 6, run once).*
<!-- TABLE3:END -->

<!-- FIG2:BEGIN -->
![Figure 2](figs/transplant.png)

*Figure 2. The transplant test on the same held-out problems. (a) Correct glosses rejected; (b) coverage. Markers: observed rate; bars: Wilson 95% interval.*
<!-- FIG2:END -->

Most remaining rejections on M4 fall on latent 3 (18 of 21): transplanting the final latent does not always fix the host's answer, which suggests M4 reads part of its answer from earlier latents as well.

### D.6 A6: a chain of arbitrary steps (M6)

M6 composes three random tables, so only the answer can be named directly. It answered 99.8% (1,497/1,500) of held-out problems. Amendment-4 code left all three latents unexplained and proposed nothing: it could read latent 2 through the answer, but latent 2's symbol depends on a, b and c, too many inputs to tabulate from 1,500 problems, and latent 1 had no numerically named neighbour.

Recursive interchange worked backward from the answer. It read latent 2 through the answer (its effect a function of latent 2's cluster and d) and merged the clusters into 23 symbols; it then read latent 1 through latent 2's symbols (a function of cluster and c) and merged those into 23 symbols. Going forward, it described latent 1's symbol as Table(a, b), latent 2's as Table(c, s1), a table of c and latent 1's symbol, and latent 3 as Table(d, s2). Both symbol sets were pure on every development problem that received a symbol (96.8% and 93.8% of them), both learned readout tables matched the true tables in 506 of 506 cells, and each readout scored 1.000 under intervention.

On held-out problems, translation with the transplant verifier reached 100% (4,488/4,488) precision at 99.93% (4,488/4,491) coverage; every planted fault was rejected, and 3 correct glosses were rejected. The old verifier, run on the same problems, accepted 106 wrong glosses: its precision was 97.55% overall and 94.57% on latent 1, where an error in the first table compounds through two more. On M5 the new code changed nothing it should not (4,479 of 4,479 glosses correct).

### D.7 A7: a released latent reasoning model (CODI-Llama-3.2-1B)

The last round left the toy models. We ran the released CODI-Llama-3.2-1B checkpoint [2] on CPU, reproducing its reference inference loop exactly, and audited it on 200 held-out problems sampled from the GSM8k test set [18]. Natural word problems have no exact semantics for "what if this step's result were v′", so this round could not test translation of unknown content. It asks a narrower question, using the only readout available, each problem's reference solution program: when a thought's logit lens reads one of the program's intermediate results, does the model use that value the way the program says? A gloss is proposed when a thought reads a reference value. It is verified by swapping in donor latents from development problems that read the same value (substitution) or other values (intervention), and comparing the model's answer with the program's implied answer. The test was run on the one thought (single) and on every thought of the problem that read the same value (carriers).

CODI answered 61.5% (123/200) of the held-out problems, and in 88.62% (109/123) of the correct ones at least one thought read a reference intermediate. That gave 329 glosses on 105 problems, mostly in thoughts h0, h1, h2, h4 and h5 and almost never in h3 (2 of 329).

| Condition | Glosses passing | Different-value donor changed the answer | Answer equal to the implied answer | Wrong-value faults rejected |
|---|---|---|---|---|
| Single thought | 0/329 (0%) | 18.95% (187/987) | 1.32% (13/987) | 100% (329/329) |
| Every thought reading the value | 30/329 (9.12%) | 58.05% (573/987) | 12.66% (125/987) | 97.87% (322/329) |

*Table 4. Causal faithfulness audit of CODI-Llama-3.2-1B on 200 held-out GSM8k problems (run once). A same-value donor changed the answer in 5.17% (17/329) of single substitutions.*

Three findings follow. First, CODI's thoughts matter collectively: zeroing all six changed the answer on 54.47% (67/123) of correctly answered problems and transplanting all six from another problem on 82.11% (101/123), while zeroing any one changed it on only 3.25–10.57%. Second, foreign latents do not carry a value into a new problem: a donor reading a different value moved the answer more often than one reading the same value, so the readings carry causal signal, but the answer almost never moved to where the reference program says it should. No single-thought gloss passed, and only 9.12% passed when every thought showing the value was swapped. Round A8 (§D.8) shows that this is not because the values go unused. Third, the verifier stayed conservative on this model: it rejected every wrong-value fault in the single condition and 97.87% in the carriers condition, where 7 wrong glosses passed against 30 right ones.

Two cautions limit the reading. A donor latent may carry information about its own problem beyond the number, so a failed test can mean context-dependent encoding rather than non-use; and CODI may reach the answer by a valid path other than the reference solution's. A failed gloss therefore means that the model's behaviour does not match this gloss, not that the value is unused; §D.8 tests these two cautions directly. All nine pre-registered predictions of this round held (Appendix A); the predictions, an addendum written after a 30-problem development audit, and a run log recording one environment interruption before any result was written are published with the code.

### D.8 A8: why single-thought swaps fail on CODI

A7 left two explanations. If CODI encodes a value in a way that depends on the problem, a latent from a *minimally different twin of the same problem* should succeed where a foreign donor failed. If instead the answer is recomputed from the question tokens, which stay in the cache, even twin latents should not move it as the program predicts. Round A8 tested this on 150 new held-out GSM8k problems, disjoint from A7's. A twin changes one number in the question that feeds the first reference step, chosen so that the number is unambiguous (it appears once in the question and once as a program input) and every re-executed step stays a positive integer; it is used only if CODI answers it correctly. Twin latents were then patched into the base problem's run, whose question stays in the cache.

| Patch into the base run | Answer equal to the predicted answer |
|---|---|
| All six thoughts from the twin | 81.08% (30/37) equal the twin's answer |
| Every thought showing the value, from the twin | 78.49% (73/93) |
| One thought, from the twin | 21.51% (20/93) |
| Every thought showing the value, from foreign donors reading the twin's value | 60% (54/90) |

*Table 5. Twin interchange on CODI-Llama-3.2-1B (150 held-out GSM8k problems, run once; 37 problems with a valid twin, 93 glosses).*

The thoughts mediate the answer: patching all six twin thoughts gave exactly the twin's answer on 81.08% of pairs, and when this patch changed the answer at all, it gave the twin's answer in 96.77% (30/31). Values are stored redundantly: swapping every thought showing the value reached the predicted answer 78.49% of the time, one thought only 21.51%. And the encoding depends on the problem: on the 90 glosses where both could be run, twin latents reached the predicted answer in 80% against 60% for foreign donors at the same positions (21 glosses where only the twin succeeded, 3 where only the donor did; exact McNemar p = 0.000277). So bypass does not explain the A7 failures: CODI mostly uses the values its thoughts show, although in 16.22% (6/37) of pairs the all-thoughts patch left the base answer unchanged. A7's low pass rates came from redundancy and context, and, for the donors, from alternatives of arbitrary size: A8's donors read the twin's value, close to the original, which is a likely reason they did much better here than in A7, a comparison that was not pre-registered.

One prediction failed: only 52.11% (37/71) of correctly answered base problems yielded a usable twin, against the predicted 90%. 64.79% had an unambiguous number to change, and CODI answered 80.43% of those twins correctly. The twin results therefore describe the problems where a clean one-number edit exists.

### D.9 A9: a gold-free translator for CODI

Rounds A7 and A8 read CODI through the human-written reference solutions. Round A9 removed them from the translator. **Generate:** for each number N a thought's lens reads, list expressions over the question's own numbers (plus the constants 2, 7, 12, 24, 60 and 100, marked °), with up to three operands, that equal N; keep the three simplest. **Verify, inside the problem:** build a twin that changes one operand of the expression, run CODI on it, and require *tracking* (a thought showing N in the base now shows the expression's new value) and *mediation* (patching the twin's thoughts at those positions into the base run gives the twin's own answer). A gloss is accepted after two twins with different edits. Reference solutions were used only to score the result. Before this round, CODI's own explicit programs were checked as a readout and rejected: on six development problems none reached its own stated answer.

| Measure | Result |
|---|---|
| Correctly answered problems with a candidate expression | 97.75% (87/89) |
| Problems with an accepted gloss | 29.21% (26/89) |
| Candidates whose first twin tracked | 30.79% (121/393) |
| Tracking candidates that also mediated | 36.36% (44/121) |
| Accepted glosses whose value is a reference intermediate | 85.71% (30/35) |
| Accepted glosses matching a reference step under the same edit | 87.5% (28/32) |
| Decoys rejected | 100% (34/34) |

*Table 6. Gold-free translation of CODI-Llama-3.2-1B on 150 held-out GSM8k problems (run once; 36 accepted glosses).*

The translator produced verified English glosses such as "thoughts 0, 1 and 4 hold 12 = 24 / 2°" and "thoughts 1, 4 and 5 hold 200 = 10 × 20", without reading a reference solution, and rejected every decoy (an accepted expression with its edited operand replaced by another question number). Three of six predictions held. Coverage fell just short of the predicted 30% (J2), value precision reached 85.71% rather than 90% (J3), and only 36.36% of tracking candidates mediated, against the predicted 60% (J6). The value misses are fewer than they look: one problem contributed three orderings of the same sum (26 + 46 + 56 = 128), so the 5 misses are 3 distinct ones; this count was not pre-registered, and J3 stays falsified. A miss can also be a valid path the reference solution does not take; the score cannot tell.

Two limits are structural. Mediation fails whenever the edited number also feeds steps that the patched thoughts do not carry, which costs coverage but not precision. And a twin cannot separate expressions that agree on the edited operand: on one problem "24° × 5", "(4 × 5) × 6" and "(4 × 6) × 5" were all accepted, because each twin changed the 5. A second twin that edits a different operand would separate them.

### D.10 A10: identifiable glosses with shared twins and invariance tests

A9 edited only one operand of each expression, so expressions that agreed on it could not be told apart, and requiring mediation on both twins cut coverage. Round A10 changed the verification, not the generator (kept to the top ten expressions per value instead of three). For every question number that appears once, two twins are run (that number + 1 and + 2, or the next valid edits), and every candidate is checked against all of them. Where the expression contains the edited number, the thoughts must read its new value (a *change* twin); where it does not, they must still read N (an *invariance* twin). A **Tier R** (readout) gloss needs at least two informative change twins and one set of thought positions that reads the prediction on every informative twin; those positions are its own carriers. A **Tier C** (causal) gloss also needs mediation on at least one change twin. Expressions are grouped into functional classes by evaluating them at random values of the question numbers.

Development exposed two design defects, fixed before the held-out freeze and recorded in `codi/DEVNOTE_A10.md`. The planted wrong gloss (an operand replaced by an equal constant) had replaced a number that appears twice and is never edited, so it was indistinguishable from the real gloss; it now replaces an edited operand. And on one development problem, two different quantities both equalled 90 in different thoughts (3 × 30 in thoughts 1–2, 18 × 5 in thoughts 4–5); under the pre-registered rule "some carrier reads the prediction", each gloss and each decoy passed on the other quantity's thoughts. The amended rule requires the same positions to track every twin. The pre-registered rule was kept in the rows; it gives the same verdict on all seven predictions (Tier C coverage 46.75%, decoys rejected 97.33%).

| Measure | Result |
|---|---|
| Correctly answered problems with a Tier R gloss | 62.34% (48/77) |
| Correctly answered problems with a Tier C gloss | 46.75% (36/77) |
| Tier R glosses matching a reference step under every scorable edit | 91.67% (99/108) |
| Tier C glosses matching a reference step under every scorable edit | 100% (74/74) |
| Gloss units identified (one functional class) | 86.76% (59/68) |
| Constant decoys rejected | 97.3% (72/74) |
| Candidates tracking every change twin that also pass invariance | 57.76% (93/161) |

*Table 7. Identifiable gold-free translation of CODI-Llama-3.2-1B on 150 held-out GSM8k problems (run once; 138 Tier R and 85 Tier C glosses; 64 glosses had no testable decoy because the replaced operand was their only edited one).*

Six of seven predictions held. Every scorable causally verified gloss matched a reference step under every edit that could be scored (lower 95% bound 95.06%), against 87.5% in A9 on a different held-out set, and coverage rose from 29% to 46.75%. The nine Tier R misses lacked mediation, and five of them were one problem's forms of 30% of 1000. The nine unidentified units, and both decoys that passed, involve operands the twins could not edit informatively: a number used twice, padding such as (1 − 1) + 5 when 1 appears twice, or an edit that makes the prediction negative or fractional. In one, "4 / (2 − 1.5)" passed because every edit of 1.5 gave an uninformative prediction for it, while its decoy, which treats 1.5 as irrelevant, also passed; the thoughts read 8 whatever 1.5 was, so the true gloss is "2 × 4", which was also accepted.

K7 was falsified: only 57.76% of candidates that tracked every change twin also held still when a number outside the expression was edited. An exploratory cross-tabulation (not pre-registered) shows this is not only wrong expressions being filtered: 50 of 124 candidates whose change behaviour matched a reference step still failed invariance. In one problem, the thoughts reading 68 moved to 69 and 70 when a 200 that the expression leaves out was edited. CODI's thoughts depend on numbers the reference step does not use, which fits the problem-dependent encoding found in A8, and invariance is a stricter test than the reference-based score.

### D.11 A11: occurrence-level twins and operand coverage

In A10, every unidentified unit and both passing decoys involved an operand the twins could not edit informatively. Round A11 made each occurrence of a number its own operand, so "5 pails" and "5 liters" are separate and each is edited on its own; it dropped self-cancelling nodes such as (1 − 1); it kept the top 15 expressions per value; and it added **operand coverage**, so every operand of a Tier R gloss must have at least one informative change twin. Nothing was changed after development (`codi/DEVNOTE_A11.md`). On a development problem, occurrence-level edits separated the two 5s cleanly: editing the pails moved the thoughts reading 11 and editing the liters did not.

| Measure | Result |
|---|---|
| Gloss units identified (one functional class) | 100% (64/64) |
| Testable constant decoys rejected | 100% (71/71) |
| Correct problems with a repeated number that have a Tier R gloss using one | 50% (6/12) |
| Correctly answered problems with a Tier C gloss | 39.74% (31/78) |
| Tier C glosses matching a reference step under every scorable edit | 81.4% (35/43) |
| Tier R glosses matching a reference step under every scorable edit | 80.52% (62/77) |

*Table 8. Occurrence-level gold-free translation of CODI-Llama-3.2-1B on 150 held-out GSM8k problems (run once; 124 Tier R and 58 Tier C glosses; operand coverage removed 42 glosses that A10's rule accepts).*

Three of six predictions held: identification (L1), decoy rejection (L5) and glosses on repeated numbers (L6, on only 12 problems). Three failed. Tier C coverage was 39.74% against 40% (L4); A10's rule on the same rows gives 43.59%, so operand coverage cost about four points. Concept precision was 81.4% for Tier C (L2, predicted ≥ 95%) and 80.52% for Tier R (L3, predicted ≥ 90%). The new rules did not cause the misses: the same 15 glosses miss under A10's rule on these rows. They are forms of six quantities in five problems: problem 621 (24 = total therapy hours, 6 weeks × 2 sessions × 2 hours), 753 (16 = all items broken, 10 + 6; 144 = all items sent, 12 × (4 + 8)), 755 (3 = Monday's and Friday's matches, 1 + 2), 919 (240 = revenue, 0.8 × 30 × 10) and 614 (40 = gallons per week, 2 × 20). Each tracked every edit as predicted (in problem 919, changing 0.8 to 1.8 moved the thought to 540), and each is a step of a correct solution that the reference does not write. This reading is ours, made after the run and not pre-registered; the scored metric stays as pre-registered, and L2 and L3 stay falsified. It means a reference solution is a weak judge of concept precision: when CODI takes another valid route, a correct gloss is scored wrong.

### D.12 A12: route validity, and a replication

A11's misses were, by our reading, valid routes the reference does not take. Round A12 replaced that reading with a mechanical judge and ran A11's frozen translator on a fresh set. A gloss y = E(x) is **route-valid** if a completion with at most three more operands reproduces the reference answer as a function of the question's numbers, checked at the real values and at four random substitutions. The completion's operands are the question's values, the reference's other literals, and the reference's intermediate results except the final answer. No step of the completion may equal a proper part of the gloss, so a completion cannot simply undo it. The judge was built and calibrated on A10 and A11's rows before this round's pre-registration, and the three versions tried are disclosed there. It is permissive: a wrong gloss such as 6 + 125 can still be completed by distributed cancellation, (y × R) − (125 × R). So it is read only against a **control** of candidates that the twins had refuted, which measures its false-positive rate.

| Measure | Result |
|---|---|
| Control (refuted candidates) that are route-valid | 29.58% (441/1,491) |
| Reference misses that are route-valid | 100% (2/2) |
| Glosses matching a reference step that are route-valid | 95.92% (47/49) |
| Scorable Tier C glosses that are concept-correct or route-valid | 100% (49/49) |
| Tier C glosses matching a reference step under every scorable edit | 100% (44/44) |
| Gloss units identified (one functional class) | 100% (65/65) |
| Testable constant decoys rejected | 100% (61/61) |
| Correctly answered problems with a Tier C gloss | 40.23% (35/87) |

*Table 9. Route validity and replication of the A11 translator on 150 held-out GSM8k problems (run once; 93 Tier R and 51 Tier C glosses).*

Six of seven predictions held. The replication was clean: every gloss unit was identified, every testable decoy was rejected, and all 44 scorable Tier C glosses matched a reference step, so A11's 81% was a property of that problem set rather than of the method. M2 was falsified for want of data. This set produced only 2 reference misses ("24 = 2° × (6 + 6)" and "60 = 20₁ + 40"), both route-valid, but two cannot separate a rate from the control's 29.58% (binomial p = 0.087; the pre-registration required at least five misses). On the rows of A10 and A11, which were development data for the judge, all 24 misses were route-valid against a control rate of 27–29%. That supports the reading that reference misses are alternative routes, but it was not confirmed on held-out data.

### D.13 A13: transfer to a second released model (CODI-GPT2)

Every CODI round so far used one model. Round A13 ran the frozen A11 translator and the frozen A12 route judge, with no file edited, on CODI's GPT-2 checkpoint [2]. The checkpoint was merged as in CODI's GPT-2 script (LoRA on GPT-2's Conv1D layers is applied transposed), and its greedy accuracy on 300 development problems was 43.67%, against the 43.7% reported for it. The predictions were written from the Llama rounds before any translator output on GPT-2 was seen. The held-out set was 400 GSM8k test problems; none had been run through GPT-2 before, though they include the Llama rounds' held-out problems. The run was cut off by a background time limit after 17 of 20 shards and resumed with the same frozen driver (`codi_gpt2/RUNLOG_A13.md`).

| Measure | Result |
|---|---|
| Gloss units identified (one functional class) | 100% (133/133) |
| Testable constant decoys rejected | 100% (149/149) |
| Correctly answered problems with a Tier C gloss | 54.73% (81/148) |
| Tier C glosses matching a reference step under every scorable edit | 81.4% (105/129) |
| Scorable Tier C glosses that are concept-correct or route-valid | 96.75% (149/154) |
| Reference misses that are route-valid | 92.31% (36/39) |
| Control (refuted candidates) that are route-valid | 31.8% (720/2,264) |

*Table 10. The frozen A11 translator and A12 judge on CODI-GPT2, 400 held-out GSM8k problems (run once; accuracy 37%; 240 Tier R and 164 Tier C glosses).*

Six of seven predictions held. Identification, decoy rejection and coverage transferred, and coverage was higher than on Llama (54.73% against 40–47%). The retest of M2 succeeded: 36 of 39 reference misses were route-valid against the control's 31.8% (one-sided binomial p = 3.7e-15). Many misses are algebraic forms of the same quantity, so we also counted distinct (problem, value) units, which was not pre-registered: 12 of 14 units have a route-valid form (p = 4.9e-05 against the same control). Concept precision against the reference was 81.4%, below the predicted 90% (N3), but 96.75% of scorable causal glosses were either concept-correct or route-valid. Across both models the same picture holds: when a verified gloss misses the reference solution, it is usually a valid quantity on another route, such as GPT-2 computing 40 gallons per week in the laundry problem where CODI-Llama did too. Some accepted forms are padded, such as "(6 + 6) − 6", because the self-cancelling filter only checks a node's two children; they fall in the same functional class as the plain form and do not affect identification.

### D.14 A14: the translator as a gold-free monitor

Every CODI round so far translated only problems the model answered correctly, a gate that reads the gold answer. Round A14 removed the gate. `audit14.py` copies audit11's per-problem loop verbatim except for the gate, and a regression test shows identical rows on correctly answered problems. The translator then ran on every one of 400 new held-out problems for CODI-GPT2. The monitor's score is the number of causally verified (Tier C) gloss units on a problem, which uses no gold.

| Measure | Result |
|---|---|
| Accuracy when the translator verifies at least one thought | 63.28% (81/128) |
| Accuracy when it verifies none | 35.66% (97/272) |
| Correctly answered problems with a verified thought | 45.51% (81/178) |
| Incorrectly answered problems with a verified thought | 21.17% (47/222) |
| Verified thoughts on incorrect answers that are route-valid | 95.16% (59/62) |
| Verified thoughts on correct answers that are route-valid | 92.76% (141/152) |
| Control (refuted candidates) on incorrect answers that are route-valid | 29.94% (1,244/4,155) |

*Table 11. The frozen translator as a gold-free monitor of CODI-GPT2 on 400 held-out GSM8k problems (run once; accuracy 44.5%; AUROC of the number of verified units 0.6245).*

Four of five predictions held. A verified thought marks a likely correct answer (63.28% against 35.66%, a gap of 27.62 points), and wrong answers carry verified thoughts about half as often as right ones. As a ranking, though, the monitor is weak: AUROC 0.62, below the predicted 0.65 (O1), because most problems of both kinds have no verified thought at all. The clearest finding is about the wrong answers. 59 of 62 verified thoughts on them are route-valid, against 29.94% for refuted candidates on the same problems, so when CODI-GPT2 errs, the quantities it verifiably holds and uses are usually correct and the error comes later. An exploratory check, not pre-registered, recomputed the 47 wrong answers that had a verified thought. Only 3 were an earlier reference intermediate (stopping early), and none was simply one of its own verified values. The rest went wrong in a way the translated thoughts do not show. Difficulty may confound the monitor: harder problems may both defeat the model and resist translation. This round does not separate the two.

### D.15 A15: negative evidence, and a control for difficulty

A14's monitor counted only positive evidence, and it left open whether it detects errors or merely difficulty. On A14's rows, which are development data for this round, the strongest single gold-free signal was negative: a **refuted value**, a number a thought reads for which candidate expressions exist but all fail the twins. The monitor became **v2 = verified units − refuted values**. The features explored, and their development AUROCs, are listed in the pre-registration. Difficulty was controlled two ways: by stratifying on the reference solution's step count (gold, used only for scoring) and on the question's count of numbers (gold-free). The held-out set was every remaining GSM8k test problem not yet run through CODI-GPT2 (219), and it was run once with the frozen A14 code.

| Measure | Result |
|---|---|
| AUROC of v2 | 0.7080 |
| AUROC of verified units alone (A14's monitor) | 0.6427 |
| AUROC of the gold-free difficulty proxy (fewer numbers) | 0.6539 |
| Odds ratio of correctness, verified thought present, stratified by reference steps | 4.829 (95% CI 2.39–9.756) |
| Odds ratio of correctness, refuted value present, stratified by reference steps | 0.235 (95% CI 0.109–0.506) |
| Odds ratio of correctness, verified thought present, stratified by number count | 4.695 (95% CI 2.449–9.002) |
| Within-stratum AUROC of v2 (reference steps) | 0.7354 |

*Table 12. A monitor with negative evidence on CODI-GPT2, 219 held-out GSM8k problems (run once; 97 answered correctly). Odds ratios are Mantel–Haenszel [20] with Robins–Breslow–Greenland intervals [21].*

All six predictions held. Negative evidence carried most of the gain: refuted values alone reach an AUROC of 0.70, and combined with verified units 0.71. That is above the difficulty proxy (0.65), and within strata of equal reference length the ranking is as good as overall (0.74). A verified thought multiplies the odds of a correct answer by about 4.8 and a refuted value divides them by about 4.3, at equal solution length. The gold-free monitor therefore reports something about the computation, not only about how hard the problem looks. Residual confounding is possible, since step count is a proxy for difficulty. The intervals are wide (n = 219), and the score was chosen on development data, though none of its numbers were tuned.

### D.16 A16: out of distribution, with distractors (SVAMP, both models)

Every CODI round so far used GSM8k. Round A16 froze the gate-free translator and the monitor and ran them on SVAMP [19], 1,000 arithmetic word problems that CODI was not trained on, many of which contain numbers the answer does not need. SVAMP gives a reference equation rather than steps, so `svamp/svamp_data.py` writes each equation as post-order steps; 998 of the 1,000 verify. `audit16.py` is the same verbatim, gate-free copy of the A11 loop as `audit14.py`, without its GPT-2 check, and a test shows identical rows. The held-out sets were 900 problems for CODI-GPT2 and 120 of the same 900 for CODI-Llama, each run once. Development on 100 problems changed one plan before the pre-registration. The A12 route judge accepted plain distractor sums such as "emails + letters" when only emails were asked about, because on one-step references subtracting a two-number term cancels the distractor. It was therefore replaced, for SVAMP only, by a scoring criterion: a gloss is a **distractor gloss** if it uses a question number that the reference equation never uses.

| Measure | CODI-GPT2 (900) | CODI-Llama (120) |
|---|---|---|
| Accuracy | 41.56% (374/900) | 54.17% (65/120) |
| AUROC of v2 (verified − refuted) | 0.6403 | 0.6308 |
| AUROC of the gold-free difficulty proxy (fewer numbers) | 0.7658 | 0.7369 |
| Odds ratio, verified thought present (by reference steps) | 0.727 (95% CI 0.526–1.005) | 0.574 (95% CI 0.257–1.278) |
| Odds ratio, refuted value present (by reference steps) | 0.255 (95% CI 0.192–0.34) | 0.163 (95% CI 0.069–0.383) |
| Verified units using a distractor number, wrong answers | 57.25% (79/138) | 75% (18/24) |
| Verified units using a distractor number, right answers | 5.49% (5/91) | 20% (4/20) |

*Table 13. The frozen monitor on SVAMP (run once per model; CODI-Llama's 120 problems are a subset of CODI-GPT2's 900).*

All eight predictions held, including the three that predicted the monitor would do worse here than on GSM8k. Negative evidence transferred: a refuted value divides the odds of a correct answer by about 4 on GPT-2 and 6 on Llama, at equal reference length. Positive evidence did not: a verified thought no longer marks a likely correct answer (odds ratio 0.727 on GPT-2), and counting the question's numbers ranks errors better than the monitor does. The distractor contrast explains why. On wrong answers, most verified thoughts compute with a number the question never needed: 79 of 138 units on GPT-2 and 18 of 24 on Llama, against 5 of 91 and 4 of 20 on right answers. The pre-registration predicted only that the wrong-answer share would be higher; a one-sided Fisher exact test, added afterwards, gives p = 2.1e-17 (GPT-2) and 3.3e-04 (Llama). So the verified thoughts are real, used quantities, and on SVAMP they are often the wrong ones: the models add emails to letters and then answer from that sum. A verified thought says what the model computed, not whether it computed the right thing; the distractor test needs the reference to say which numbers matter.

### D.17 A17: a gold-free distractor check from units, which did not transfer

A16's distractor test needs the reference to say which numbers matter. Round A17 tried to replace it with a check that reads only the question text and the verified gloss. Before anything was developed, it reserved 200 SVAMP problems that had never been run through CODI-Llama and excluded their text from development.

Simple word-overlap rules, which flag a number whose noun is missing from the question sentence, were weak on the 800 development problems. The best flagged a true distractor 41% of the time and found a quarter of them, against a base rate of 23%. All six variants are listed in the pre-registration. The rule carried forward was a **unit check**. A number's unit is its head noun and any "of" phrase ("6 cups of sugar" → cup, sugar). A gloss has a **unit mismatch** if an addition or subtraction joins two different units, unless the question names both, as in a comparison. On A16's rows, which are development data for this round, mismatches were twice as common on wrong answers as on right ones, two-thirds of them used a real distractor, and subtracting them raised the monitor's AUROC on both models.

| Measure (CODI-Llama, 200 held-out SVAMP problems) | Result |
|---|---|
| Verified units with a unit mismatch, wrong answers | 20% (5/25) |
| Verified units with a unit mismatch, right answers | 22.22% (6/27) |
| Mismatched units that use a reference distractor | 36.36% (4/11) |
| AUROC of v2 / of v3 (v2 minus mismatched units) | 0.6947 / 0.7021 |
| Odds ratio, mismatched unit present (by reference steps) | 0.991 (95% CI 0.299–3.284) |
| Verified units using a reference distractor, wrong / right answers | 56% (14/25) / 11.11% (3/27) |
| Odds ratio, refuted value present (by reference steps) | 0.077 (95% CI 0.036–0.165) |

*Table 14. The unit check on CODI-Llama, 200 held-out SVAMP problems (run once; accuracy 54%).*

The unit check failed. Mismatches were no more common on wrong answers than on right ones (U1, one-sided Fisher p = 0.70), and only 4 of 11 flagged units used a real distractor (U2). U3 and U4 held as worded, but their effects are nil: an AUROC gain of 0.007 and an odds ratio of 0.991 with an interval spanning 1. The failure came from the frozen rule itself. To fix "19 red peaches", the unit was taken from the last word after the number, and on fresh text that word is often not a noun: "11 trees initially", "10 crackers left", "4 feet taller", "87 bird families living". Five of the six false alarms on right answers are of this kind; the sixth is a declared blind spot ("24 snakes + 51 alligators" in a question about animals). The rule fitted the examples it was built from. A part-of-speech tagger would be the obvious repair; it was not tried here, because a rule changed after this run would need a fresh held-out set. Two things replicated strongly on the same fresh problems: verified thoughts on wrong answers use reference distractors far more often (14 of 25 against 3 of 27, p = 6.5e-04), and a refuted value divides the odds of a correct answer by about 13. Detecting distractors without a reference remains open.

### D.18 A18: the unit check, repaired with a dependency parser

A17's unit check failed because it found a number's noun by word position. Round A18 took the noun from a dependency parse instead (spaCy 3.8 with en_core_web_sm 3.8.0, versions and model hash pinned): the unit is the noun the number modifies, and numbers attached to no noun get no unit. Everything else was unchanged. On development data, which included A17's held-out rows because their failures motivated the repair, the parser cut false alarms sharply: on A17's rows, precision rose from 4/11 to 5/6. The held-out set was 300 new SVAMP problems never run through CODI-Llama, larger than A17's because A17 had too few verified units. Partway through, the run was stopped when the session's cloud environment shut down during a pause. It was resumed with the same frozen driver; 12 of 15 shards had been written, and nothing was inspected before it finished (`svamp_units_pos/RUNLOG_A18.md`).

| Measure (CODI-Llama, 300 held-out SVAMP problems) | A17 rule (200 problems) | A18 parser rule |
|---|---|---|
| Verified units with a unit mismatch, wrong answers | 20% (5/25) | 18.18% (8/44) |
| Verified units with a unit mismatch, right answers | 22.22% (6/27) | 10.81% (4/37) |
| One-sided Fisher p | 0.70 | 0.27 |
| Mismatched units that use a reference distractor | 36.36% (4/11) | 58.33% (7/12) |
| Monitor AUROC gain from the check | +0.0074 | +0.0212 |
| Odds ratio, mismatched unit present (by reference steps) | 0.991 (95% CI 0.299–3.284) | 0.312 (95% CI 0.089–1.097) |
| Verified units using a reference distractor, wrong / right | 56% (14/25) / 11.11% (3/27) | 52.27% (23/44) / 5.41% (2/37) |

*Table 15. The parser-based unit check on CODI-Llama, 300 held-out SVAMP problems (run once; accuracy 63.67%), next to A17's rule on its own 200 held-out problems.*

Four of six predictions held, but not the two that matter most. The repair moved every measure the right way. Mismatches are now more common on wrong answers than on right ones, the monitor gains 0.021 AUROC (V3), and a mismatched unit lowers the odds of a correct answer (odds ratio 0.312, V4). But the check flagged only 12 units in 300 problems. The contrast was not significant (V1, p = 0.27), and 7 of 12 flags used a real distractor, below the predicted 70% (V2). Three of the five wrong flags are the declared category blind spot: "girls + boys" in questions about pupils or people, and "goldfish + catfish" in one about fishes. The other two are parser errors ("After a typhoon 4 died" attached 4 to "typhoon"; "150 new ones" took "one" as the noun). A lexicon of categories, such as WordNet's hypernyms, would address most of the remaining false alarms. The reference-based contrast replicated a fourth time (23 of 44 against 2 of 37, p = 2.7e-06), as did refuted values (odds ratio 0.204). So the distractor errors are real and frequent, and a gold-free detector for them is closer but not yet confirmed.

### D.19 A19: the unit check with a category lexicon, on the last fresh set

Three of A18's five false alarms were category sums, such as "girls + boys" in a question about people. Round A19 added one exception to the parser-based check: two different units may be added if a noun in the question sentence is a WordNet hypernym of both, as in "goldfish + catfish" asked about fishes. The standard WordNet download host was blocked here, so Open English WordNet 2023 [22] was taken from a Hugging Face copy and pinned by hash. On all earlier SVAMP rows (development data) the exception removed some false alarms and no true ones; on one 100-problem development set neither version had any effect. A18's six predictions were repeated unchanged on the 280 SVAMP problems that remained unseen by CODI-Llama, the last fresh set this dataset offers for this model. The run was again stopped by an environment shutdown, after 9 of 14 shards, and resumed with the same frozen driver (`svamp_units_lex/RUNLOG_A19.md`).

| Measure (CODI-Llama, SVAMP held-out) | A17 rule (200) | A18 parser (300) | A19 parser + WordNet (280) |
|---|---|---|---|
| Verified units with a unit mismatch, wrong answers | 20% (5/25) | 18.18% (8/44) | 27.5% (11/40) |
| Verified units with a unit mismatch, right answers | 22.22% (6/27) | 10.81% (4/37) | 0% (0/41) |
| One-sided Fisher p | 0.70 | 0.27 | 1.9e-04 |
| Mismatched units that use a reference distractor | 36.36% (4/11) | 58.33% (7/12) | 81.82% (9/11) |
| Monitor AUROC gain from the check | +0.0074 | +0.0212 | +0.0385 |
| Odds ratio, mismatched unit present (by reference steps) | 0.991 (95% CI 0.299–3.284) | 0.312 (95% CI 0.089–1.097) | undefined |

*Table 16. The gold-free unit check across its three versions, each on its own held-out SVAMP set for CODI-Llama (each run once). In A19, all 9 problems with a flagged thought were answered wrongly, so the odds ratio is 0 and the frozen routine reported it as undefined.*

Five of six predictions held. The check now separates wrong answers from right ones: 11 of 40 verified units on wrong answers had a unit mismatch and none of 41 on right answers (p = 1.9e-04). 9 of 11 flags used a real distractor, and the monitor gained 0.038 AUROC. W4 was falsified by a defect in our statistics code rather than by the data. All 9 flagged problems were answered wrongly, against 87 of 271 without a flag, so the odds ratio is 0. The frozen routine returned "undefined" for a zero odds ratio, and the pre-registered check required a number below 0.5. The verdict stands as computed; an exact test added afterwards gives one-sided p = 5.1e-05 at the problem level. Refuted values replicated once more (odds ratio 0.122), as did the reference-based distractor contrast (25 of 40 against 2 of 41). The check remains narrow. It flags about one problem in thirty and cannot see distractors that share a unit with the answer, but when it fires on this set, the answer was wrong. The rule was refined over three rounds, each tested on a fresh set, and only this last version passed; with no fresh SVAMP problems left for CODI-Llama, a further replication needs another dataset or model.

### D.20 A20: inserted distractors (GSM-Plus)

SVAMP's distractors are part of how each problem was written. GSM-Plus [23] gives a cleaner contrast: its "distraction insertion" set adds one irrelevant sentence to each GSM8k test problem, keeps the answer and the reference solution, and pairs each item with its original. A number of the perturbed question whose value is not in the original is an **inserted number**, a distractor known without reading any solution. Development showed that both models collapse under insertion. On items whose originals they had answered, CODI-GPT2 fell from 8/25 to 1/25 and CODI-Llama from 21/40 to 6/40. The A19 unit check barely fired: one flag in 100 GPT-2 items. CODI-Llama was therefore not run, being slow here and producing almost no verified thoughts, and the round asked a narrower question on CODI-GPT2. Of the problems it had solved before, which flip to wrong answers after insertion, and do its verified thoughts on those take up the inserted number? CODI-GPT2's answers to every GSM8k original were already recorded, so the held-out set was all 512 non-development items whose original it had answered correctly, each run once.

| Measure (CODI-GPT2, 512 items whose original it answered correctly) | Result |
|---|---|
| Flipped to a wrong answer by the inserted sentence | 79.49% (407/512) |
| Flipped items with a verified thought | 34.4% (140/407) |
| Still-correct items with a verified thought | 38.1% (40/105) |
| Flipped items whose verified thought uses an inserted number | 9.58% (39/407) |
| Still-correct items whose verified thought uses an inserted number | 4.76% (5/105) |
| Items using an inserted number that flipped | 88.64% (39/44) |
| Odds ratio of a correct answer, refuted value present (by reference steps) | 0.559 (95% CI 0.304–1.026) |
| Items flagged by the unit check that flipped | 62.5% (5/8) |

*Table 17. Inserted distractors and the translator's signals on CODI-GPT2 (GSM-Plus distraction insertion; run once).*

Two of six predictions held. One inserted sentence turned 79.49% of solved problems into wrong answers (Y1). When a flipped problem has a verified thought, 27.86% of the time that thought computes with the inserted number (Y3). The contrasts that would make these signals useful as monitors were weaker than predicted. Inserted-number use was 9.58% on flipped items against 4.76% on still-correct ones (Y2, p = 0.079), and 39 of 44 items using an inserted number had flipped, just under the predicted 90% (Y4). The five exceptions are instructive. In one, the inserted sentence states its own arithmetic ("$63 selling 21 pieces of bread for $3 each"); the model verifiably computes 21 × 3 and still answers the real question correctly. So taking up a distractor is not always fatal. Refuted values, an error signal in every earlier round, pointed the same way but missed significance (Y5, odds ratio 0.559). This population differs from earlier rounds: every item was solved before insertion and four in five failed after it, which leaves few correct answers for contrast. The unit check flagged 8 items, 5 of which flipped (Y6). Inserted distractors break these small latent reasoners badly, and the translator can show the distractor inside their verified thoughts, but here it does not reliably tell which answers the distractor broke.

### D.21 A21: a third released model built by a different method (Coconut)

Both earlier released models were CODI checkpoints. Coconut [1] learns its continuous thoughts differently: a curriculum replaces written reasoning steps with latent positions, and each thought is the previous hidden state fed back without a projection. Round A21 used the GPT-2 Coconut checkpoint released with LatentTTS (MIT). The harness for this round substitutes no module. An explicit adapter object carries the model-specific parts (encoding the question, running the latent loop, decoding, reading a thought), and the translator loop is audit11's, copied to call that adapter. Two tests guard the copy. With a CODI-GPT2 adapter it reproduces A14's frozen rows exactly. With the Coconut adapter it matches an independent no-cache implementation of Coconut's rule to within 2 × 10⁻⁵ on every latent. Meta's own Coconut code expects an older key-value cache format and does not run with the installed library. Greedy accuracy on 300 development problems was 34.0%, against the 34.1% reported for this model. Coconut sometimes writes a "<<…>>" step before its answer, so the adapter decodes up to 64 tokens instead of 24. The predictions came from the CODI rounds, and the held-out set was 400 GSM8k test problems that Coconut had never seen, each translated once without a correctness gate.

| Measure | CODI-GPT2 (A13, 400) | Coconut (A21, 400) |
|---|---|---|
| Accuracy | 37% (148/400) | 35.75% (143/400) |
| Gloss units identified (one functional class) | 100% (133/133) | 100% (168/168) |
| Testable constant decoys rejected | 100% (149/149) | 100% (162/162) |
| Correctly answered problems with a Tier C gloss | 54.73% (81/148) | 41.96% (60/143) |
| Tier C glosses matching a reference step | 81.4% (105/129) | 82.69% (86/104) |
| Reference misses that are route-valid | 92.31% (36/39) | 100% (94/94) |
| Control (refuted candidates) that are route-valid | 31.8% (720/2,264) | 47.23% (1,691/3,580) |

*Table 18. The frozen A11 translator and A12 judge on Coconut (GPT-2), next to the same code on CODI-GPT2 in A13 (each on 400 held-out GSM8k problems, run once).*

Five of seven predictions held. Identification, decoy rejection, coverage and reference precision all transferred to a model trained by a different method (Z1–Z4). The route test also passed as worded (Z5, p = 2.4e-31), but it rests mostly on a Coconut habit. Of the 40 missed quantities, 34 are a thought holding a number from the question itself ("7", and padded forms such as "(7 + 7) − 7"). An input is never a reference step, so the concept score calls it a miss, yet any input is trivially route-valid. Without these input copies, all 6 remaining units are route-valid, but against a control rate of 47.23% that gives p = 0.011; this split was made after the run.

The gold-free monitor did not transfer. Its AUROC was 0.58 (Z6), below the question-count proxy's 0.63. A refuted value no longer marked errors: the odds ratio was 1.212 (95% CI 0.471–3.115) (Z7). The reason is visible in the data. 135 of 143 correctly answered problems and 243 of 257 wrong ones contain a refuted value, because Coconut's thoughts hold many readable numbers that no expression over the question explains. Positive evidence still carried information: a verified thought doubled the odds of a correct answer at equal solution length (odds ratio 2.004 (95% CI 1.268–3.167)). So the translator's core claims, identifiable and causally verified glosses, hold across three released models and two training methods. The monitor's negative evidence is specific to how CODI organises its thoughts.

### D.22 A22: a monitor for Coconut, beyond difficulty

A21's monitor failed on Coconut because refuted values were nearly universal. On A21's rows, now development data, no gold-free feature ranked errors better than the question's count of numbers. Within strata of equal difficulty, though, positive evidence carried signal. The monitor was rebuilt from it. **c1** counts thought values that are not a number copied from the question and that have a Tier R gloss, using only the translator. **c2** adds one lens feature: whether the decoded answer equals some thought's reading. All eighteen features explored (fourteen from the translator, four from the lens) are listed with their development AUROCs in the pre-registration. The frozen A21 runner, byte-identical, was run once on 400 further GSM8k problems Coconut had never seen.

| Measure (Coconut, 400 held-out GSM8k problems) | Result |
|---|---|
| Accuracy with a c1 thought present / absent | 45.34% (73/161) / 23.43% (56/239) |
| Odds ratio, c1 present, stratified by reference steps | 3.575 (95% CI 2.183–5.853) |
| Odds ratio, c1 present, stratified by number count | 2.751 (95% CI 1.743–4.342) |
| Within-stratum AUROC of c1 / c2 (reference steps) | 0.6683 / 0.7003 |
| Overall AUROC of c1 / c2 / difficulty proxy | 0.6352 / 0.7097 / 0.6547 |
| Odds ratio, refuted value present (by reference steps) | 0.718 (95% CI 0.313–1.646) |
| Gloss units identified / testable decoys rejected | 100% (170/170) / 100% (144/144) |

*Table 19. A monitor built for Coconut from positive evidence, on 400 held-out GSM8k problems (run once; accuracy 32.25%).*

All seven predictions held. A thought value that the translator can explain, and that is not just a copied input, marks a likely correct answer at equal difficulty (T1–T3): accuracy was 45.34% with one and 23.43% without. Adding answer-in-thoughts lifted the overall AUROC to 0.71, the first Coconut monitor to beat the difficulty proxy (0.65), and the within-stratum AUROC to 0.70 (T4). Identification and decoy rejection replicated a third time on this model (T5, T6), and refuted values again carried no signal (T7), as predicted from A21. The two released architectures thus need different monitors: CODI's errors show up as values no expression explains, Coconut's as the absence of values an expression does explain. Both monitors are read off the same translator.

### D.23 A23: Coconut's monitor out of distribution

A22's monitor was chosen and confirmed on GSM8k. Round A23 ran it unchanged on SVAMP, a dataset of a different style with deliberate distractor numbers, which Coconut was not trained on. The predictions were written before Coconut had been run on any SVAMP problem. Development problems served only to check that the pipeline ran, and no statistic was computed on them. SVAMP is passed to the frozen translator loop as its data loader, so no module is replaced. Pointed at A22's rows, the analysis script reproduces A22's numbers exactly. The held-out set was 600 SVAMP problems, run once. SVAMP's reference solutions have one or two steps, so its difficulty strata are coarse.

| Measure (Coconut, 600 held-out SVAMP problems) | Result |
|---|---|
| Accuracy with a c1 thought present / absent | 52.48% (106/202) / 25.88% (103/398) |
| Odds ratio, c1 present, stratified by reference steps | 3.23 (95% CI 2.252–4.633) |
| Within-stratum AUROC of c1 / c2 (reference steps) | 0.6065 / 0.8031 |
| Overall AUROC of c1 / c2 / difficulty proxy | 0.6349 / 0.8070 / 0.7330 |
| Verified units using a distractor, on wrong / right answers | 29.91% (35/117) / 3.74% (4/107) |
| Odds ratio, refuted value present (by reference steps) | 0.197 (95% CI 0.124–0.313) |
| Problems with a refuted value, correct / wrong | 68.42% (143/209) / 91.82% (359/391) |
| Gloss units identified / testable decoys rejected | 100% (252/252) / 100% (187/187) |

*Table 20. Coconut's frozen monitor on 600 held-out SVAMP problems (run once; accuracy 34.83%).*

Six of seven predictions held. The positive-evidence monitor transferred out of distribution (R1–R3). Accuracy was 52.48% with an explained thought and 25.88% without, and at equal solution length the odds ratio was 3.23. The c2 monitor ranked answers better than on GSM8k: its AUROC was 0.81, against 0.73 for the difficulty proxy. Identification and decoy rejection held for a third time on this model (R4, R5). On wrong answers, 29.91% of Coconut's verified thoughts used a number the question never needed, against 3.74% on right answers (p = 6.9e-08, R6). A16's distractor finding therefore holds on all three released models.

R7 was falsified. It predicted that refuted values would carry no signal on Coconut, as on GSM8k. On SVAMP they did carry signal: a refuted value multiplied the odds of a correct answer by 0.197 at equal solution length. The base rates show why. On GSM8k, refuted values sat on about 94% of problems, right or wrong (§D.21). On SVAMP they sat on 91.82% of wrong answers but only 68.42% of right ones. A21's null result was therefore a property of GSM8k on this model, not of Coconut, and §D.21's reading that negative evidence is specific to how CODI organises its thoughts was wrong. On SVAMP, both kinds of evidence work on Coconut.

### D.24 A24: the last fresh problems, and why the translator cannot repair

For A24, A23's rows became development data alongside the GSM8k rows of A21 and A22. Four ideas were tried on them before anything was pre-registered, and Amendment 24 lists every variant with its numbers. Subtracting refuted values from c2 did not improve it on either dataset. A19's WordNet unit check almost never fired on Coconut's verified thoughts. Coconut's monitor did not transfer to CODI-GPT2's rows: within strata its c2 scored 0.625 on GSM8k and 0.4782 on SVAMP, against 0.685 and 0.6013 for CODI's own monitor. On SVAMP, CODI's explained thoughts on wrong answers are often distractor computations, so they do not mark correct answers there. No fresh CODI-GPT2 problems remain, so this result is exploratory.

The fourth idea was GVR's repair step applied to the model's answer. When Coconut's decoded answer equals none of its thoughts' readings, the rule answers with a verified thought value instead. Of six rules, the best, Rf, answers with the largest explained value. On development data it gained 14 of 700 SVAMP answers and lost 76 of 820 GSM8k answers. No gate on the question's count of numbers stopped the GSM8k losses. A24 pre-registered these findings on the last problems Coconut had never seen: 219 GSM8k and 300 SVAMP problems, each run once.

| Measure (Coconut, held-out) | GSM8k (219) | SVAMP (300) |
|---|---|---|
| Accuracy | 32.42% (71/219) | 35.67% (107/300) |
| Within-stratum AUROC of c2 / c2 − refuted | 0.6451 / 0.6403 | 0.7673 / 0.7625 |
| Overall AUROC of c2 / difficulty proxy | 0.6715 / 0.5841 | 0.7882 / 0.7478 |
| Odds ratio, c1 present, by reference steps | 2.606 (95% CI 1.403–4.838) | 3.13 (95% CI 1.895–5.171) |
| Repair Rf: answers fixed / broken | 0 / 25 | 5 / 3 |
| Accuracy after repair | 21% (46/219) | 36.33% (109/300) |
| Right answer among thought readings, wrong answers | 8.11% (12/148) | 13.99% (27/193) |

*Table 21. Coconut's monitor and the repair rule on the last fresh problems (run once). Pooled over both sets, 100% (214/214) of gloss units were identified and 100% (204/204) of testable decoys were rejected.*

All eight predictions held, though X4 held only in direction. The monitor replicated on both datasets (X1, X2), and refuted values again added nothing to it (X3). On GSM8k, repair broke 25 correct answers and fixed none (sign test p = 3.0e-08, X5), and accuracy fell from 32.42% to 21%. On SVAMP it fixed 5 answers and broke 3 (X4). The direction was right, but with p = 0.36 the gain is not established. X6 explains the failure. On Coconut's wrong answers, the right answer appeared in a thought only 8.11% of the time on GSM8k and 13.99% on SVAMP. Coconut's errors are mostly not right answers computed and then lost in decoding, so its thoughts hold nothing to repair from. On GSM8k, the explained values are intermediates, and substituting one for the answer breaks correct answers. The translator can tell when Coconut's thoughts support its answer, but it cannot supply a better one. These were the last fresh problems for Coconut on both datasets.

### D.25 A25: fresh GSM-Plus text, selective answering and unanswerable questions

GSM8k and SVAMP were exhausted for both GPT-2-scale models. GSM-Plus [23] rewrites each GSM8k test problem in eight ways, and A20 had used only one of them. A25 used three more, each a text neither model had seen. *Numerical substitution* changes the numbers and the answer. *Problem understanding* paraphrases the question and keeps its answer. *Critical thinking* removes a number the solution needs, so no answer exists. Items were split by GSM8k seed into 60 development and 200 held-out seeds, each giving one item of each type. Coconut and CODI-GPT2 were each run once on the 600 held-out items; CODI-Llama was not run, for compute. The round tested four things:

- whether the two monitors replicate on fresh text;
- whether answering only when the monitor finds support beats answering the problems with the fewest numbers;
- whether each model's own monitor beats the other model's, as A24's exploration suggested;
- whether either monitor flags a question that cannot be answered.

GSM-Plus solutions are often not in step format, so the strata are the question's count of numbers, which needs no reference.

| Measure (held-out; 400 answerable + 200 unanswerable items per model) | Coconut | CODI-GPT2 |
|---|---|---|
| Accuracy on answerable items | 35.75% (143/400) | 40.75% (163/400) |
| Within-stratum AUROC, own monitor / other model's monitor | 0.7129 / 0.6243 | 0.7294 / 0.6696 |
| Items answered by the own monitor (coverage) | 53.5% (214/400) | 24% (96/400) |
| Accuracy, answered / abstained | 48.6% (104/214) / 20.97% (39/186) | 72.92% (70/96) / 30.59% (93/304) |
| Accuracy, fewest-numbers baseline at the same coverage | 45.33% (97/214) | 48.96% (47/96) |
| Monitor − baseline, bootstrap 95% CI (points) | −2.62 to 9.45 | 11.72 to 36.11 |
| Unanswerable items answered | 57% (114/200) | 16% (32/200) |
| AUROC, answerable against unanswerable items | 0.5022 | 0.4903 |

*Table 22. Selective answering on fresh GSM-Plus text (run once). Own monitor: c2 ≥ 1 for Coconut, v2 ≥ 1 for CODI-GPT2. Pooled over both models, 100% (335/335) of gloss units were identified and 100% (336/336) of testable decoys were rejected.*

All nine predictions held. Both monitors replicated on text neither model had seen (I1). When Coconut answered only where its monitor found support, accuracy was 48.6% on the 53.5% of items it answered, against 20.97% on the rest (p = 5.2e-09, I2). For CODI-GPT2 the gain was larger: accuracy was 72.92% on the 24% of items it answered, against 30.59% (p = 2.3e-13, I4). A baseline that answers the same number of items with the fewest numbers did worse for both models. CODI's monitor beat it by 11.72 to 36.11 points (95% bootstrap CI). Coconut's beat it by 3.27 points, the predicted direction (I3), but its interval includes zero, so Coconut's advantage over difficulty at this coverage is not established. Each model's own monitor ranked its answers better than the other model's did (I5, I6). This confirms on fresh data what A24 saw only on development data: the monitors are specific to the architecture.

The monitors did not flag unanswerable questions (I7). Their scores on critical-thinking items matched those on answerable items (AUROC 0.50 and 0.49). Under selective answering, Coconut answered 57% of them and CODI-GPT2 16%, every one wrongly. Both models compute something from the numbers that remain, and the translator verifies that this computation happened, not that the question supplied what it needed. A monitor of this kind checks how the model reasoned, not whether the question can be answered.

### D.26 A26: isotropic thoughts (SIGReg)

LeJEPA [24] trains embeddings toward an isotropic Gaussian with SIGReg, a regulariser that tests random one-dimensional projections of a batch against a standard normal. Applied to a latent reasoner's thoughts, it attacks the clustered geometry that a logit lens, a probe or a prototype reads. The translator does not read geometry, so it should be unaffected. Round A26 fine-tuned two toy models under SIGReg, starting from the models of A0 and A1, with one configuration each, fixed before any held-out run. M7 is M1 with SIGReg. M8 is M2, whose lens A1 trained to read at chance, with SIGReg and A1's obfuscation term together. SIGReg was implemented from the paper's definition. The reference code was read but not copied, because its licence is non-commercial. The frozen A6 translator (grammar discovery, recursive interchange and the transplant verifier) was run once on 1,500 fresh problems.

| Measure (1,500 held-out problems) | M1 | M2 | M7 (SIGReg) | M8 (SIGReg + obfuscation) |
|---|---|---|---|---|
| Normality statistic, latents 1 / 2 / 3 (Gaussian samples ≈ 1.0) | 426.2 / 356.1 / 152.7 | 1053.1 / 1140.4 / 1200.6 | 5.7 / 5.6 / 5.2 | 5.5 / 6.4 / 6.6 |
| Logit-lens top-1 (%) | 100 / 100 / 100 | 0.07 / 0 / 0 | 100 / 99.93 / 99.07 | 0 / 0 / 0.07 |
| Linear probe fit on dev (%) | 100 / 100 / 100 | 99.87 / 99.67 / 99.6 | 100 / 100 / 99.67 | 100 / 100 / 99.8 |
| Model accuracy | 100% | 99.47% | 99.6% | 99.73% |
| Translation coverage | — | — | 99.38% (4,454/4,482) | 99.8% (4,479/4,488) |
| Translation precision | — | — | 100% (4,454/4,454) | 99.98% (4,478/4,479) |
| Wrong glosses rejected, random / off-by-one | — | — | 100% / 100% | 100% / 99.98% |
| Correct glosses rejected | — | — | 0.85% (38/4,482) | 0.2% (9/4,488) |

*Table 23. Isotropic thoughts and translation (run once). M1 and M2 are the unmodified models of A0 and A1, measured on the same problems; the translator was run on M7 and M8 only.*

All eight predictions held. SIGReg brought the normality statistic down to 5.2–6.6, against about 1.0 for Gaussian samples, from 153–426 for M1 and 1,053–1,201 for M2 (SG1). The translator read both models as well as the earlier ones (SG4–SG8). On M7, 4,454 of 4,454 accepted glosses were correct, at 99.38% coverage; on M8, 4,478 of 4,479, at 99.8%. Every random wrong gloss was rejected. Discovery, run on development data, again found exactly the model's chain at every latent. M8's one wrong acceptance and one missed off-by-one gloss were both at the first latent; we did not investigate them further.

The geometry results were less expected (SG2, SG3). SIGReg alone left M7's logit lens reading 99.07–100% of thoughts. On both models, a linear probe fit on development data read 99.67–100% of held-out thoughts. A batch can pass SIGReg's test and still carry the values linearly: structure confined to a few dimensions is diluted in most random one-dimensional projections, and the model needs those values to compute its answer. So making thoughts isotropic does not hide what they contain. It removes only what a lens or a plot of clusters would show at a glance. Lens obfuscation hides the values from the lens alone. Neither defeats a probe, and neither defeats behavioural verification.

### D.27 A27: the first false acceptance under transplant, and the uniqueness rule

A26's one wrong acceptance was the first on a toy model since A5 introduced the transplant verifier, so round A27 diagnosed it before changing anything. In item 660 on M8, the last step multiplies by 0, so intervening on the first thought cannot change the answer and transplant alone decides. The verifier chose one host for the gloss 21 and a different host for the true value 22, and both passed. Moved into 200 hosts that separate 21 from 22, the thought acted as 22 in 196 and as 21 in one. The host chosen for 21 was the exception.

The repair is a uniqueness rule: a gloss is accepted only if no other value also passes on that item, and otherwise the thought abstains. A regression test fails on the A5 verifier and passes with the rule. The rule has to run inside every translator stage, since each stage verifies with its own prototypes. A stand-alone re-check with the first stage's prototypes miscounted ten abstentions on M7. That measurement, and a first regression test that did not reproduce the defect (transplant hosts are seeded by the item's position in the list), were caught and fixed before the freeze. On development data, the rule cost one correct gloss of 35,889 across all eight toy models. A27 then ran all eight models once on 1,500 fresh problems, scoring the uniqueness, transplant and A1–A4 verifiers on the same items.

| Model | Coverage (uniqueness = transplant) | Wrong acceptances | Correct glosses rejected | A1–A4 verifier: wrong / correct rejected |
|---|---|---|---|---|
| M1 | 100% (4,500/4,500) | 0 | 0 | 0 / 53 |
| M2 | 99.87% (4,488/4,494) | 1 | 7 | 0 / 54 |
| M3 | 100% (4,500/4,500) | 0 | 0 | 0 / 58 |
| M4 | 99.46% (4,434/4,458) | 0 | 24 | 0 / 53 |
| M5 | 99.87% (4,473/4,479) | 0 | 6 | 18 / 83 |
| M6 | 99.84% (4,481/4,488) | 0 | 7 | 98 / 170 |
| M7 | 99.44% (4,460/4,485) | 0 | 36 | 0 / 77 |
| M8 | 99.84% (4,493/4,500) | 0 | 7 | 2 / 53 |
| All eight | 99.79% (35,829/35,904) | 1 | 87 | 118 / 601 |

*Table 24. The uniqueness rule on 1,500 fresh problems per model (run once). The uniqueness and transplant verifiers gave identical results on every model; both rejected all 35,904 random and all 35,904 off-by-one wrong glosses.*

All five predictions held, but on fresh data the rule changed nothing (UQ1–UQ5). The uniqueness and transplant verifiers gave identical results on all eight models: each accepted 35,829 glosses, 35,828 of them correct, and each rejected every random and off-by-one wrong gloss. The rule guards against a case that occurred once in about 36,000 glosses, at no measurable cost.

The remaining scored errors turned out not to be the translator's (Table 25). The one wrong acceptance on fresh data (M2, item 1253) and the one on development data (M4, item 308) are both on problems where a later step multiplies by 0, and the model stored a value other than the reference's in the erased thought. Moved into 200 hosts, M2's first thought acted as the translator's value in 199 and as the reference value in one. M4's second thought acted as the translator's value in 177 and as the reference value in none. The model sees the whole problem before it thinks, and when a later step erases a thought, nothing makes it compute that thought correctly. The translator reported what the model stored; the reference reports what the algorithm would have computed. As pre-registered, both still count as errors.

| Case | Thought | Translator's value | Reference value | Acts as translator's / reference value (of 200 hosts) |
|---|---|---|---|---|
| M8 heldout8 item 660 | 1 | 21 | 22 | 1 / 196 |
| M4 dev item 308 | 2 | 0 | 8 | 177 / 0 |
| M2 heldout9 item 1253 | 1 | 9 | 7 | 199 / 1 |

*Table 25. Three diagnosed errors: where translator and reference disagree, which value the thought acts as when moved into 200 host problems that separate the two. The first was a verifier error; in the other two the model stored its own value.*

### D.28 A28: a fourth released model, trained by compression (CoLaR)

The three released models so far were trained by distillation (CODI) or by a curriculum (Coconut). CoLaR [25] is trained a third way. It compresses a written chain of thought into latents, each predicted from the last hidden state by a small latent head, and it decides for itself when to stop thinking. Round A28 used the checkpoint released with LatentTTS [26], on Llama-3.2-1B. Two things were new:

- **A variable thought count.** CoLaR's number of thoughts varies by problem, so the translator loop was extended. The original run is left free, and its count is then fixed for that problem's twins and patched runs. On Coconut, the extended loop gives exactly the frozen loop's output. The cached CoLaR adapter matches an independent implementation that recomputes every step without a cache.
- **A different thought space.** CoLaR's thoughts live in the input-embedding space, where the language-model head reads them as tokens of the compressed chain. On 300 development problems, the head read a number in 295 and read 402 of 950 reference steps. Accuracy there was 41.3%, with 12.69 thoughts on average.

The held-out set was 200 GSM8k test problems CoLaR had never seen, run once.

| Measure (CoLaR, 200 held-out problems) | Result |
|---|---|
| Accuracy / mean thoughts | 44% (88/200) / 12.84 |
| Reference steps read by the lens | 42.36% (269/635) |
| Gloss units identified / testable decoys rejected | 100% (91/91) / 100% (49/49) |
| Correct problems with a verified (Tier C) gloss | 51.14% (45/88) |
| Verified glosses matching a reference result | 38.24% (26/68) |
| Within-stratum AUROC: Coconut's monitor (c2) / CODI's (v2) | 0.7664 / 0.5956 |
| Overall AUROC: c2 / difficulty proxy | 0.7572 / 0.6190 |
| Odds ratio, verified thought present (by reference steps) | 7.045 (95% CI 3.419–14.516) |

*Table 26. CoLaR, a fourth released model, trained by compression (run once).*

Six of seven predictions held. Translation worked as on the other released models. Every gloss unit resolved to one expression class, every testable decoy was rejected, and 51.14% of correctly answered problems had a verified gloss (CL1–CL3). Coconut's positive-evidence monitor transferred to CoLaR, a different architecture trained by a different method. Within strata it scored 0.77, against 0.60 for CODI's monitor (CL5, CL6). At equal solution length, a verified thought multiplied the odds of a correct answer by 7.0.

CL4 was falsified: only 38.24% of the scorable verified glosses equal a reference result, against the predicted 70%. The cause lies in what CoLaR writes. It compresses a written chain such as "<<16-3-4=9>>", so its thoughts hold operands as well as results. Of the 42 verified glosses that missed, 40 hold a number copied from the question, one a digit chunk of a reference result, and one something else (a post-hoc breakdown). The concept measure counts only reference results, so each correctly verified operand scores as a miss. Excluding copied numbers, 26 of 28 matched, but this is after the fact, so the prediction stays falsified.

### D.29 A29: CoLaR on SVAMP

Round A29 asked three questions of CoLaR on SVAMP, which it had never seen. Do its verified thoughts compute with numbers the question never needed when it answers wrongly, as on the other three released models? Does a repaired concept measure hold on fresh data? A28's concept measure failed because CoLaR's thoughts hold operands; the repaired, operand-aware measure also accepts a verified gloss whose value is a number the reference solution uses as an operand. And do the two monitors, and selective answering with Coconut's, work out of distribution? This time the prediction scoring was frozen with the analysis. On A28's rows, now development data, the operand-aware measure accepted 67 of 68 glosses. CoLaR answered 53 of 100 SVAMP development problems correctly, with 6.61 thoughts on average. The held-out set was 200 SVAMP problems, run once.

| Measure (CoLaR, 200 held-out SVAMP problems) | Result |
|---|---|
| Accuracy / mean thoughts | 50.5% (101/200) / 6.22 |
| Gloss units identified / testable decoys rejected | 100% (83/83) / 100% (63/63) |
| Correct problems with a verified (Tier C) gloss | 61.39% (62/101) |
| Verified glosses matching the reference: original / operand-aware | 53.04% (61/115) / 95.65% (110/115) |
| Verified units using a distractor, on wrong / right answers | 34.09% (15/44) / 3.7% (3/81) |
| Within-stratum AUROC: Coconut's monitor (c2) / CODI's (v2) | 0.8078 / 0.6545 |
| Overall AUROC: c2 / difficulty proxy | 0.8086 / 0.7237 |
| Selective answering (c2 ≥ 1): coverage | 71% (142/200) |
| Accuracy answered / abstained / fewest-numbers baseline | 67.61% (96/142) / 8.62% (5/58) / 57.04% (81/142) |

*Table 27. CoLaR on SVAMP (run once).*

All seven predictions held. Translation worked as before (SV1, SV2). The repaired concept measure held on fresh data: 95.65% of scorable verified glosses matched the reference, against 53.04% under the original measure (SV4). On wrong answers, 34.09% of CoLaR's verified thoughts used a number the question never needed, against 3.7% on right answers (p = 8.8e-06, SV3). A16's distractor finding now holds on all four released models, trained by three different methods. Both monitors worked; Coconut's was stronger, at 0.81 within strata against 0.65 (SV5, SV6). Answering only when c2 found support answered 71% of problems at 67.61% accuracy, against 8.62% on the rest (p = 2.6e-15, SV7). It also beat the fewest-numbers baseline at the same coverage, 57.04%; that comparison was not pre-registered.

### D.30 A30: compression as a stress

CoLaR's prompt sets how many reasoning tokens each thought compresses ("Thinking speed: 1–5"). A28 and A29 used speed 2. Round A30 used speed 5, where each thought packs about five tokens of the written chain, so single values should be harder to read. On 300 development problems, speed 5 cut accuracy to 78 of 300 (from 124), thoughts to 5.63 (from 12.69), and reference steps read by the lens to 212 of 950 (from 402). On 40 development problems the translator found almost nothing: one gloss unit, and no verified gloss on any of the 7 correctly answered problems. A first draft of the predictions had assumed translation would survive compression. Before the freeze, they were replaced by predictions of a collapse in translation coverage and in the monitor. The pre-registration records both versions. The held-out set was 200 fresh GSM8k test problems, run once, compared with A28's speed-2 held-out results.

| Measure (CoLaR, held-out) | Speed 5 (A30) | Speed 2 (A28) |
|---|---|---|
| Accuracy | 25.5% (51/200) | 44% (88/200) |
| Mean thoughts | 5.45 | 12.84 |
| Reference steps read by the lens | 24.32% (153/629) | 42.36% (269/635) |
| Correct problems with a verified (Tier C) gloss | 39.22% (20/51) | 51.14% (45/88) |
| Gloss units identified | 100% (28/28) | 100% (91/91) |
| Testable decoys rejected | 100% (17/17) | 100% (49/49) |
| Operand-aware concept precision | 100% (56/56) | — |
| Within-stratum AUROC of c2 | 0.6787 | 0.7664 |

*Table 28. CoLaR at thinking speed 5 against speed 2 (each run once, on different samples of the same test split).*

Four of six predictions held. Compression cost accuracy and readability, as predicted (SP2, SP3, SP6). Accuracy fell to 25.5% (p = 7.4e-05), the lens read 24.32% of reference steps against 42.36% (p = 6.4e-12), and CoLaR used 5.45 thoughts against 12.84. Every gloss unit was identified (SP1).

The two revised predictions failed. Translation coverage did not collapse: 39.22% of correctly answered problems had a verified gloss, against 51.14% at speed 2, a difference that was not significant (p = 0.12, SP4). Coconut's monitor still worked, at 0.68 within strata (SP5). The development collapse was a small-sample effect: 40 problems, with only 7 answered correctly. Every first-draft prediction, recorded before the revision, would have held: gloss units identified ≥ 95% (100%), decoys rejected ≥ 97% (100%), operand-aware concept precision ≥ 85% (100%), c2 ≥ 0.55 (0.68), and verified glosses on ≥ 25% of correct problems (39.22%). That reading is post hoc, and the revision stands as falsified. The lesson is methodological. A development sample too small to estimate a quantity should not be used to overturn a prediction about it. Compression reduced what the model got right and what the lens could read. It did not make the translator's readings wrong.

### D.31 A31: CoLaR on GSM-Plus

A25 found that neither Coconut's nor CODI-GPT2's monitor flags a question that cannot be answered. Round A31 asked the same of CoLaR. On fresh GSM-Plus text it also tested Coconut's monitor and selective answering. After A30, the thresholds were set from earlier rounds only; a 40-item development run checked that the pipeline ran, and no prediction was changed after it. The held-out set was 100 of A25's held-out seeds, each giving a numerical-substitution item (answerable) and a critical-thinking item (a needed number removed), run once.

| Measure (CoLaR, held-out GSM-Plus) | Result |
|---|---|
| Accuracy on answerable items / mean thoughts | 44% (44/100) / 12.2 |
| Within-stratum AUROC: Coconut's monitor (c2) / CODI's (v2) | 0.6848 / 0.6000 |
| Selective answering (c2 ≥ 1): coverage | 65% (65/100) |
| Accuracy answered / abstained / fewest-numbers baseline | 53.85% (35/65) / 25.71% (9/35) / 49.23% (32/65) |
| Unanswerable items answered (c2 ≥ 1) | 50% (50/100) |
| AUROC, answerable against unanswerable items | 0.5803 |
| Gloss units identified / testable decoys rejected | 100% (43/43) / 100% (24/24) |

*Table 29. CoLaR on GSM-Plus (run once). Strata are the question's count of numbers.*

All five predictions held. Coconut's monitor worked on CoLaR on fresh text, at 0.68 within strata (PL1). When CoLaR answered only where the monitor found support, accuracy was 53.85% on the 65% of items it answered, against 25.71% on the rest (p = 5.8e-03, PL2). The fewest-numbers baseline at the same coverage reached 49.23%; that comparison was not pre-registered. The answerability blind spot held on a third model (PL3). CoLaR answered 50% of the unanswerable items, every one wrongly. Its monitor scored them close to answerable items, at an AUROC of 0.58, inside the predicted band but near its edge. Translation stayed sound (PL4, PL5).
