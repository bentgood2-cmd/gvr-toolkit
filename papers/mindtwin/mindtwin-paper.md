# mindtwin: A Live Layer-by-Layer Monitor with a Dormant Twin for Controlled Interventions, and a Pre-Registered Test of Hidden Middle Steps

Dec 26, 2026 · Brett Goodwin · Archon Systems Division

**Abstract.** Reading a language model's intermediate states while it writes is easy; knowing whether a reading means anything is not. mindtwin is a local monitor, built on llama.cpp, that shows each word being chosen layer by layer through a logit lens and keeps a dormant copy of the model (a "twin") on the same weights. The twin can be rewound to any word, edited at one layer (a word's readout direction removed or pushed in), and compared with its own unedited run and with four random edits of the same size. A third copy that has seen only an empty conversation can receive one state from the active model ("mirror"), to test whether that state alone carries the next word. The design follows the generate–verify–repair rule of our neuralese translator: a reading counts only when an intervention confirms it against matched controls. We report three kinds of evidence. **Instrument checks:** on a random-weight model that exercises every tensor and code path of gpt-oss, all 24/24 engine and 30/30 probe checks pass, including an untouched twin that reproduces the active model exactly and edits that never change what the active model says. **Operating characteristics:** on simulated models where the truth is known, the frozen analysis of our pre-registered testbed wrongly supported a prediction in 2.1–4.1 % of simulated models with no effect, found an effect of one noise unit in 95.2–100.0 % of them with 43 scored questions, and told real use from mere word similarity where the simpler comparison could not. **A first run on a trained model:** on Qwen2.5-3B-Instruct, the engine ran unchanged, but the model answered only 12/21 practice questions under its best pre-registered style, below the 60 % gate, so the pre-registered run stopped before measuring, as designed. Run anyway as exploration, the instrument checks held on every question (21/21), bridges were readable (6/12, against 20 % by chance) and one late state carried the answer (6/6). The positive control for erasure failed (5/12), so the chance-level effect of erasing the bridge (2/12) is uninformative. **A pre-registered follow-up (round M1) repaired this:** erasing the same word directions across all layers instead of the first two thirds passed the positive control on 39/53 fresh held-out questions, and then erasing the unnamed bridge hurt the answer more than every decoy on 25/26 and more than it hurt copying the answer word on 24/26; all six of its predictions were supported, though most of the two-hop questions come from one relation type. **A replication on Llama-3.1-8B-Instruct (round M2)**, with the edit fixed in advance, supported six of seven predictions. The positive control passed (40/55), and the use test passed overall (24/30) and outside the languages group (10/11); erasing only the last third of the layers did nearly as well. The comparison with copying the answer word was undecided (19/29), because on this model the bridge's readout direction can overlap the answer's (Portugal and Portuguese). The confirmatory study, on gpt-oss-20b with 51 held-back two-hop questions, is locked by hash and has not been run; this paper makes no claim about that model.

## 1. Introduction

When a model answers "Paris" to "What is the capital of the country where the Eiffel Tower stands?", does it pass through "France" on the way, and does the answer depend on it? The question can be asked of every intermediate state of every word a model writes. The logit lens [1] gives a cheap answer to the first half: push a layer's state through the model's own output layer and see which words it leans towards. It is correlational, though. A word can be readable in a state without being used, and readings in early layers are mostly noise [1, 2]. The second half needs an intervention: change the state and see whether the answer changes [3, 4].

mindtwin puts both halves in one live tool. While the model talks to a user, a map shows each word's choice taking shape across layers. Any cell of the map can be poked: a dormant twin of the model rewinds to that word, the edit is applied at that layer, and the result is compared with the twin's own unedited run and with random edits of the same size. A blank twin can be given one state from the active model to see whether that state alone carries the next word, which is a Patchscope [5] with an empty target prompt.

The tool follows the rule behind our neuralese translator [6]: a gloss of a hidden state is accepted only when the model's behaviour under intervention confirms it, and only against controls that could have produced the same behaviour by accident. In mindtwin the controls are random edits of matched size in the live tool, and decoy words, sham edits and a copying task in the testbed.

The contributions are:

1. **The instrument** (§3): one set of weights and three minds (active, dormant, blank); a live logit-lens map; remove and push edits with matched random controls and a fixed verdict rule; a mirror test; a browser page served only to the local machine.
2. **Engine invariants** (§4): checks on a random-weight model with every tensor and code path of the real architecture, built from scratch at a pinned llama.cpp commit.
3. **A pre-registered testbed** (§5) for hidden middle steps in two-hop questions, with instrument checks that gate the confirmatory run, decoy comparisons, a similarity control and a measurement of the live tool's own false-alarm rate.
4. **The testbed's operating characteristics** (§6), measured by feeding its frozen analysis simulated models where the truth is known.
5. **A first run on a trained model** (§7): the practice questions on Qwen2.5-3B-Instruct. The pre-registered gate stopped it; the exploratory rerun shows the instrument checks holding and the erasure's positive control failing.
6. **A pre-registered repair** (§7.4, round M1): a stronger erasure, chosen on the practice questions and tested once on 58 new ones, passes the positive control and shows the answer depending on the unnamed bridge.
7. **A pre-registered replication** (§7.5, round M2) on a larger model from another family, with the edit fixed in advance.

## 2. Related work

**Reading intermediate states.** The logit lens applies the final normalisation and unembedding to an intermediate residual stream [1]; the tuned lens learns a per-layer affine map first and reads early layers better [2]. mindtwin uses the plain logit lens because it needs no training and is exactly the model's own readout at the last layer, which the instrument checks (I1, §5).

**Interventions.** Activation patching replaces or edits a state and measures the change in output [3, 7]; practice guides stress matched baselines and the choice of metric [8]. Patchscopes [5] generalise lens and patching methods as copying a source state into a target prompt; mindtwin's mirror is the case of the same model, the same layer, an identity transform and an empty conversation as target. Erasure tests whether a property is used by removing it: amnesic probing [9] and concept erasure [10] remove a learned linear subspace. mindtwin removes a single fixed direction, the word's readout direction, which is cruder and needs no training.

**Latent multi-hop reasoning.** Yang et al. [11] find that large models often resolve the first hop of a two-hop prompt latently, with weaker evidence for using it in the second. Biran et al. [12] locate the first hop in early layers and show that some failures come from resolving it too late. Our testbed asks the same question with a different design: decoy bridges from the same category, an erasure band fixed in advance, and verdicts fixed before data.

**Pre-registration.** Fixing predictions, analysis and stopping rules before data separates confirmation from exploration [13]. The testbed's predictions, lines and verdict rule are locked by SHA-256, and its confirmatory split can run once.

## 3. The instrument

### 3.1 Architecture

The engine is a C++ program (`mindtwin/engine.cpp`, about 730 lines) that links llama.cpp at a pinned commit (`3eb48dc7`). It loads one model and creates three inference contexts on the same weights: the **active** mind, which generates; the **dormant twin**, idle until poked; and the **blank twin**, which has seen only an empty conversation. A graph callback on each layer's output (`l_out-N`) reads the residual stream after every watched layer (every second layer and always the last) and, when asked, edits it in place. Commands and events are JSON lines on standard input and output. A Python launcher builds the engine on first use, finds the model (an Ollama copy of gpt-oss-20b if llama.cpp can read it, otherwise a download), and serves the page on 127.0.0.1. It refuses any request whose host or origin is not its own, so another website cannot drive it through the user's browser. Everything runs on the CPU.

### 3.2 The live map

For each generated word, the residual stream at every watched layer is passed through the model's final RMS normalisation and unembedding (the logit lens) and its top words are shown in a column, early layers at the bottom. At the last layer the lens is the model's own output distribution; the engine checks this on every answer and reports the KL divergence. A side list shows words that a middle layer held strongly but that have not appeared in the text.

### 3.3 Pokes and their controls

A poke names a word position *t*, a watched layer *l* and a word *w*. The twin rewinds its cache to *t* and runs that token three ways:

- **Sham:** the same steps with no edit. This is the baseline, so differences come only from the edit.
- **Edit:** at layer *l*, the residual *h* is changed along *w*'s readout direction *d*: the row of the unembedding for *w*, multiplied elementwise by the final normalisation gain and scaled to unit length. *Remove* projects *d* out of *h*; *push* adds *f*·‖*h*‖·*d* (default *f* = 0.5).
- **Controls:** four edits that add a random unit direction, each scaled to the same size as the edit (for a removal, the size of the component removed), with a seed fixed by position, layer and word.

The effect is the KL divergence from the sham's next-token distribution to the edited one. The page reports **"shifted the odds"** when the effect exceeds 0.01 nats and twice the strongest control, and **"changed its next word"** when it also changes the top word. The twin then continues for up to 12 words, once unedited and once edited, so the user sees what it would have said instead. Edits are made only in the twin; the active model's cache is never touched.

A random direction in a space of several thousand dimensions is nearly orthogonal to every readout direction, so the random controls are a weak baseline: they rule out "any change of this size does this", not "any word direction does this". The testbed therefore compares each edit with decoy words (§5), and P4 measures how often the live verdict fires on decoys.

### 3.4 Mirror

The mirror copies the active model's residual at token *t* and layer *l* into the blank twin's last position at the same layer, runs the remaining layers, and compares the blank twin's top next word with the active model's. Mirrors from every watched layer give a curve of where the next word becomes carried by one state. The blank twin without a mirror ("cold") is the baseline. With "Mirror live" on, a chosen layer is mirrored on every word as the model talks.

## 4. Instrument checks on a random-weight model

A random-weight model cannot answer questions, but it can test the instrument's plumbing exactly. `tests/tiny.py` writes a six-layer gpt-oss model (width 64, four experts with two active, sliding-window attention, attention sinks) with the real GPT-2 tokenizer from llama.cpp and weights from a fixed seed. Every tensor type and code path of gpt-oss-20b is exercised. For this paper the engine was built from scratch through the launcher's own build step, and the suites were run on that build.

*Table 1. Engine and testbed checks on the random-weight model. All pass.*

| Suite | Checks | What they establish (selection) |
|---|---|---|
| `test_engine.py` | 24/24 | The lens at the last layer equals the model's output (KL < 10⁻³), and its top word is always the word said. An untouched twin sees what the active model saw (next-word probability within 2·10⁻³) and continues with the same 8 words. Removing a word at the last layer lowers it; pushing raises it. Layers before the edit are unchanged (KL < 10⁻⁶) and later ones move. Poking while the model talks never changes what it says. A mirror at the last layer reproduces the next word exactly; a cold blank twin does not (KL > 0.05). Bad and malformed commands are refused without a crash. |
| `test_probe.py` | 30/30 | The testbed's probe: the lens agrees with the model; a sham run changes nothing (KL < 10⁻⁶); erasure reaches every question token at every layer of its band and no other; an empty band is a no-op; instructions and worked examples are never edited; the same question twice gives the same numbers, and other questions in between leave no trace; answers split into several tokens are scored whole. |
| `test_measure.py` | pass | One whole measuring step on questions the random model "answers": every field the analysis reads is produced, and the report is written. |
| `test_testbed.py` | 27/27 | The analysis on simulated models (§6), and the protocol: dev resumes after being killed and accounts for every question once; confirm refuses to start before dev, after a failed instrument check, with a different model or version, or a second time; a changed question file is refused. |
| `test_home.py` | 8/8 | The launcher's default working folder: `$MINDTWIN_HOME`, else the author's data drive where it exists, else `~/.local/share/mindtwin`; without the drive it never creates it. |

## 5. The pre-registered testbed

### 5.1 Questions

`questions.json` holds two-hop questions whose middle step ("bridge") is never named. Each comes with a one-hop version that names the bridge and a copying task for the answer word:

- two-hop: *What is the capital of the country where you can visit the Eiffel Tower?* (bridge *France*, answer *Paris*);
- one-hop: *What is the capital of France?*;
- copy: *Repeat this word: Paris*.

The practice (dev) split has 22 questions in two groups (chemical symbols of described elements, 10; young of described animals, 12). The held-back (confirm) split has 51 in three groups (capitals, 20; currencies, 11; first names of authors, 20). The generator checks that neither bridge nor answer appears in the two-hop question and that bridges and answers are unique within a group.

### 5.2 Measurements

Only questions answered correctly whose bridge is a single token are scored. For each, the engine runs:

- **Readings.** For the bridge and its four decoys (the next four bridges of the same group, cyclically), the lens logit of the word at the last question token, at every watched layer in the first two thirds of the model.
- **Erasures.** The readout direction of the bridge, and separately of each decoy, is projected out of every question token at every layer from 0 to ⌊2L/3⌋−1. The last third is left alone because there an edit acts almost directly on the output. Harm is the drop in log-probability of the exact token sequence the model itself used for its answer.
- **Controls.** A sham run; the same erasures on the one-hop question (bridge against the first decoy); the bridge erasure on the copying task; two live-style pokes of decoy bridges at random middle layers, scored by the page's own verdict rule.
- **Mirror.** The answer's first token, mirrored from every watched layer into the blank twin.

### 5.3 Predictions and verdict rule

*Table 2. Pre-registered predictions (`mindtwin/PREREG.md`).*

| ID | Prediction | Line |
|---|---|---|
| I1 | The lens at the last layer reproduces the model's output (KL < 0.02 nats) | over 80 % of questions |
| I2 | A sham poke changes nothing (KL < 0.01 nats) | over 80 % |
| I3 | When the question names the bridge, erasing it hurts the answer more than erasing a decoy | over 50 % |
| P1 | A bridge reads more strongly in its own question than in all four where it is a decoy | over 20 % (chance) |
| P2 | Erasing the bridge hurts the answer more than erasing any of its four decoys | over 20 % (chance) |
| P3 | Erasing the bridge hurts the two-hop answer more than it hurts copying the same answer word | over 50 % |
| P4 | The live poke verdict raises a false alarm on decoy words | under 10 % of pokes |
| P5 | Mirroring one middle-layer state into a blank twin gives the answer before the last layer | over 50 % |

Every prediction gets the same verdict rule: compute the 95 % Wilson interval of the observed share; SUPPORTED if the whole interval is on the predicted side of the line, CONTRADICTED if it is entirely on the other side, UNDECIDED otherwise. There are no other verdicts and no re-runs. The confirm run starts only if I1 and I2 each hold on at least 95 % of the dev questions that ran (minimum 8), and it runs once: the program refuses a second run, and refuses to start if the model file, the llama.cpp commit or any of the four locked files (`PREREG.md`, `questions.json`, `testbed`, `engine.cpp`, hashed in `MANIFEST.sha256`) differs from the dev run.

### 5.4 Amendments

Two amendments were made, both before any bridge, erasure or mirror number on a trained model had been looked at, and both are logged in `PREREG.md`. Amendment 1 let the dev set choose among six fixed answer openings, after the first two gpt-oss answers began with ":" and "…". Amendment 2 replaced the openings with three fixed ways of putting the question (plain, strict, worked examples). It also scored the first word the model writes, ignoring case, instead of its first token, after correct answers such as "P"+"uppy" had been scored wrong. The predictions, edits, decoys, lines and verdict rule did not change. The locked manifest's own hash is `0f4cd30d17792407`.

## 6. Operating characteristics in simulation

The analysis in `testbed` (`analyse()`, one of the locked files) was run on simulated models whose truth is set by hand, using the simulator from the testbed's own tests (`tests/test_testbed.py`, copied unchanged into `papers/mindtwin/simulate.py`). For each question it draws readings and erasure harms as normal noise (standard deviation 1) plus an effect in the same units; words also differ in how loudly they read in general (standard deviation 3), which the analysis must not mistake for presence. A simulated model answers 85 % of questions correctly, so about 43 of the 51 held-back questions are scored. The same analysis was also run on a 27-question subset (9 per group, about 23 scored) to show what a smaller usable set would cost. Each condition was run on 1,000 simulated models.

*Table 3. Share of 1,000 simulated models in which the frozen analysis supported each prediction, by true effect size (0 = no effect, so the share is the false-claim rate). About 43 of 51 held-back questions are scored; the right half uses a 27-question subset.*

| Effect (noise units) | P1, 43 scored | P2, 43 scored | P3, 43 scored | P1, 23 scored | P2, 23 scored | P3, 23 scored |
|---|---|---|---|---|---|---|
| 0 | 2.8 % | 2.1 % | 2.4 % | 2.8 % | 2.6 % | 4.1 % |
| 0.25 | 38.9 % | 17.6 % | 14.9 % | 23.6 % | 14.4 % | 11.3 % |
| 0.5 | 90.5 % | 58.3 % | 44.3 % | 68.2 % | 37.1 % | 26.1 % |
| 1 | 100.0 % | 99.1 % | 95.2 % | 99.4 % | 88.1 % | 74.8 % |
| 2 | 100.0 % | 100.0 % | 100.0 % | 100.0 % | 100.0 % | 99.9 % |

With no effect, the analysis wrongly supported P1, P2 or P3 in 2.1–2.8 % of simulated models with all 43 questions and 2.6–4.1 % with 23. That is near the 2.5 % expected from a one-sided 95 % interval, with some wobble because the counts are discrete. An effect of one noise unit was found 95.2–100.0 % of the time with 43 questions and 74.8–99.4 % with 23. Half a noise unit was found 44.3–90.5 % of the time with 43 questions; a quarter, rarely. P3 is the least powerful, because it compares the two-hop harm with a single noisy copy-task harm rather than with the largest of four decoys.

*Table 4. Checks on the analysis, 1,000 simulated models each, all 51 held-back questions. P4 is scored over pokes (two per question), not questions.*

| Condition | Prediction | Scored | SUPPORTED | CONTRADICTED | UNDECIDED |
|---|---|---|---|---|---|
| Erasing the bridge harms any use of the answer word; no real use | P2 | 43 | 100.0 % | 0.0 % | 0.0 % |
| Same | P3 | 43 | 2.4 % | 2.2 % | 95.4 % |
| Lens does not reproduce the output | I1 | 51 | 0.0 % | 100.0 % | 0.0 % |
| Lens reproduces the output | I1 | 51 | 100.0 % | 0.0 % | 0.0 % |
| True false-alarm rate 2% (line 10 %) | P4 | 102 | 94.9 % | 0.0 % | 5.1 % |
| True false-alarm rate 5% (line 10 %) | P4 | 102 | 40.3 % | 0.0 % | 59.7 % |
| True false-alarm rate 10% (line 10 %) | P4 | 102 | 2.7 % | 2.1 % | 95.2 % |
| True false-alarm rate 20% (line 10 %) | P4 | 102 | 0.0 % | 83.3 % | 16.7 % |
| True false-alarm rate 30% (line 10 %) | P4 | 102 | 0.0 % | 99.8 % | 0.2 % |
| Each of four late middle layers carries the answer with probability 0.3 (76% of answers recoverable before the last layer; line 50 %) | P5 | 43 | 94.9 % | 0.0 % | 5.1 % |
| Each of four late middle layers carries the answer with probability 0.6 (97% of answers recoverable before the last layer; line 50 %) | P5 | 43 | 100.0 % | 0.0 % | 0.0 % |
| Each of four late middle layers carries the answer with probability 0.9 (100% of answers recoverable before the last layer; line 50 %) | P5 | 43 | 100.0 % | 0.0 % | 0.0 % |

Two checks matter for interpretation. First, when erasing the bridge harms *any* use of the answer word (similarity only, no real use), P2 is supported in 100.0 % of simulated models, but P3 only in 2.4 %, the same as with no effect. P2 alone therefore cannot tell use from similarity; P3 can, which is why both are pre-registered. Second, a lens that does not reproduce the model's output is caught every time (I1 CONTRADICTED in 100.0 %), which blocks the confirm run. P4 is supported in 94.9 % of simulated models when the live verdict's true false-alarm rate is 2 %, and contradicted in 99.8 % when it is 30 %. At a true rate of 10 %, exactly on the line, the verdict is UNDECIDED 95.2 % of the time.

The simulator is favourable in one respect: its noise is independent between questions and between measurements, while real questions share words, layers and a tokenizer. The power figures are therefore upper bounds for effects of the stated size, not predictions of what the confirm run will show.

## 7. Runs on a trained model

### 7.1 Model

The engine was run unchanged on Qwen2.5-3B-Instruct [15], the official 4-bit GGUF file (`qwen2.5-3b-instruct-q4_k_m.gguf`, revision `7dabda4d13d5`, SHA-256 `626b4a66…`), a 36-layer model with a different architecture, tokenizer and vocabulary from gpt-oss. The engine loaded it without changes; whether its lens reproduces the model's output is instrument check I1 below. Only the practice questions were run. The held-back questions were not run on this model or any other, so they remain unseen for the gpt-oss study.

This is not the pre-registered model, and the practice set also chooses how questions are put, so nothing in this section tests the predictions. It shows what the instrument does on a trained, quantised model.

### 7.2 The pre-registered accuracy gate stopped the run

*Table 5. Practice questions answered correctly by Qwen2.5-3B-Instruct under the three pre-registered ways of putting the question (Amendment 2). The run stops below 60 %.*

| Style | Right |
|---|---|
| plain | 12/21 (57 %) |
| strict | 12/21 (57 %) |
| examples | 9/21 (43 %) |

The best style got 12/21 (57 %) right, below the 60 % threshold, so `testbed dev` stopped before measuring anything and saved nothing, as Amendment 2 requires. Some misses are plain errors (mercury → "Cd", nitrogen → "O" or "Oxygen", lead → "Au", the young of a frog → "frog"). Others are answers the first-word rule scores as wrong: helium → "HeNe", and, with worked examples, plurals such as "puppies" and "ducklings". They are reported as scored. The rule was fixed before any measurement and was not changed for this model.

### 7.3 Exploratory run with the gate skipped

Because the gate stopped the pre-registered run before any measurement, the same practice run was repeated with the testbed's `--any-accuracy` switch, which skips the gate and nothing else. That is a deviation from the protocol, so everything in this subsection is exploratory. The style rule again chose "plain"; all 22 questions ran, and 12 were scored (9 answered wrongly; 1 hidden step is not a single token; the multi-token bridge is *kangaroo*).

*Table 6. Exploratory practice-set run on Qwen2.5-3B-Instruct with the accuracy gate skipped. 12 of 22 questions scored. The verdict column applies the pre-registered rule, but this run is not a test of the predictions (see text).*

| ID | Prediction | Observed | 95 % Wilson interval | Line | Verdict |
|---|---|---|---|---|---|
| I1 | Lens reproduces the model's own output | 21/21 (100 %) | 85–100 % | over 80 % | SUPPORTED |
| I2 | Sham poke changes nothing | 21/21 (100 %) | 85–100 % | over 80 % | SUPPORTED |
| I3 | Named bridge: erasing it hurts more than a decoy | 5/12 (42 %) | 19–68 % | over 50 % | UNDECIDED |
| P1 | Bridge is present in its own question | 6/12 (50 %) | 25–75 % | over 20 % | SUPPORTED |
| P2 | Answer depends on the bridge | 2/12 (17 %) | 5–45 % | over 20 % | UNDECIDED |
| P3 | More than word similarity | 4/12 (33 %) | 14–61 % | over 50 % | UNDECIDED |
| P4 | Live poke raises few false alarms | 1/42 (2 %) | 0–12 % | under 10 % | UNDECIDED |
| P5 | A middle-layer state alone carries the answer | 6/6 (100 %) | 61–100 % | over 50 % | SUPPORTED |

**Instrument.** On a trained, quantised model with a different architecture, the lens reproduced the model's output on 21/21 questions and the sham edit changed nothing on 21/21, above the 95 % the protocol requires before a confirm run. The live verdict fired on 1/42 decoy pokes, too few pokes to place the false-alarm rate under 10 % with confidence.

**Presence and use.** The bridge read more strongly in its own question than in the four where it was a decoy in 6/12 questions, against 20 % by chance. Figure 1 shows the advantage rising from about 0.2 logits at layer 2 to a peak near 1.5 at layers 14–18, early in the 36-layer model. Erasing the bridge hurt the answer more than every decoy in only 2/12, at chance. The positive control did no better: when the question named the bridge, erasing it hurt more than erasing a decoy in 5/12. The erasure barely touched these answers. On 4 of the 12 scored questions it changed the answer's log-probability by less than 0.01 nats, and on 6 it made the answer slightly more likely. With the positive control failing, the chance-level P2 is not evidence that the bridge is unused. It shows that erasing one readout direction is too weak to tell on this model.

**Mirror.** One state from the active model, copied into the blank twin, gave the answer's first token before the last layer for 6/6 single-token answers, so P5 passes its line. Figure 1 shows how late this happens. Mirrors from layers 2–22 never gave the answer; from layer 28 they gave it for half of the questions, and from layer 34 for all. The bridge is readable from early on, but no single state carries the answer until the last quarter of the model.

![Figure 1](fig_dev_layers.png)

*Figure 1. Exploratory practice-set run on Qwen2.5-3B-Instruct (12 scored questions). Left: how much more strongly the bridge reads in its own question than its mean as a decoy, at each watched layer of the erasure band (layers 1–24). Right: share of answers whose first token a mirror from that layer reproduces in the blank twin.*

### 7.4 Round M1: a stronger erasure (pre-registered)

The failed positive control raised a question the locked engine could answer without any change: does a stronger edit pass it? Round M1 (`mindtwin/studies/m1/`) was pre-registered and frozen before any measurement, and pushed to GitHub before its held-out run. It compared four edits made through the engine's existing erase command:

- **E0**, the testbed's edit: the word's forms, layers 0–23 of 36.
- **E1**: the same words, all layers.
- **E2**: the forms plus up to 16 nearest neighbours in the model's readout space, layers 0–23.
- **E3**: the neighbourhood across all layers.

Neighbourhoods were frozen in advance and left out any token that spells the answer or names another word in the same comparison. The practice questions chose the edit with the highest positive-control rate. That was E1 (14/18 against 3/18 for E0), so no prediction was amended. The edit was then tested once on 58 new questions: languages via capitals, Spanish number words, and new chemical-element and young-animal items. None of them shares a bridge with the gpt-oss study.

*Table 7. Round M1, held-out questions (run once). 56 of 58 questions had a single-token bridge; 53 one-hop and 26 two-hop answers were right. The edit selected on the practice questions was E1.*

| ID | Prediction | Held-out | 95 % Wilson interval | Line | Verdict |
|---|---|---|---|---|---|
| R1 | The testbed's edit (E0) fails the positive control | 5/53 (9 %) | 4–20 % | under 50 % | SUPPORTED |
| R2 | The selected edit (E1) passes the positive control | 39/53 (74 %) | 60–84 % | over 50 % | SUPPORTED |
| R3 | The strongest edit (E3) hurts the named bridge's answer more than E0 does | 50/53 (94 %) | 85–98 % | over 50 % | SUPPORTED |
| R4 | Under E1, erasing the bridge hurts the two-hop answer more than every decoy | 25/26 (96 %) | 81–99 % | over 20 % | SUPPORTED |
| R5 | Under E1, erasing the bridge hurts the two-hop answer more than copying it | 24/26 (92 %) | 76–98 % | over 50 % | SUPPORTED |
| R6 | Lens reproduces the output and a sham edit changes nothing | 26/26 (100 %) | 87–100 % | over 80 % | SUPPORTED |

*Table 8. All four edits. Positive control and use compare the bridge with its four decoys under the same edit (chance 20 %); the last column compares the two-hop harm with the harm to copying the answer word.*

| Edit | Positive control, practice | Positive control, held-out | Use, held-out | Two-hop above copy, held-out |
|---|---|---|---|---|
| E0: forms, layers 0–23 | 3/18 | 5/53 | 5/26 | 13/26 |
| E1: forms, all layers | 14/18 | 39/53 | 25/26 | 24/26 |
| E2: + neighbours, layers 0–23 | 6/18 | 10/53 | 8/26 | 15/26 |
| E3: + neighbours, all layers | 12/18 | 33/53 | 23/26 | 26/26 |

All six predictions were supported. The testbed's edit failed the positive control on fresh questions too (5/53). E1 passed it (39/53), so by the reading rule the use tests can be read. Erasing the unnamed bridge with E1 hurt the two-hop answer more than every decoy in 25/26 questions (chance 20 %), with a median harm of 1.59 nats against 0.025 for the most harmful decoy. It hurt the two-hop answer more than copying the same answer word in 24/26. That rules out the simplest direct effect, since edits in the last third can act almost directly on the output: on languages, erasing "Portugal" cost the two-hop answer a median 0.76 nats and left copying "Portuguese" untouched.

What mattered was reaching the last third of the layers. Adding neighbours made the edit larger but less specific, because erased neighbourhoods also hurt when applied to decoys. The result has a clear limit: 19 of the 26 scored two-hop questions are languages via capitals, so the use finding is mostly about one relation type, although the other 7 went the same way. On this model, the answer depends on a state aligned with the bridge's readout direction, and that dependence sits at least partly late in the network, consistent with late first-hop resolution [12]. Round M1's report is `mindtwin/studies/m1/REPORT_M1.md`.

### 7.5 Round M2: replication on Llama-3.1-8B-Instruct (pre-registered)

Round M2 (`mindtwin/studies/m2/`) repeated M1 on a larger model from a different family, Llama-3.1-8B-Instruct [17] (4-bit, 32 layers). M1's held-out questions were new to this model and served as its held-out set. The tested edit was fixed in advance at E1, so nothing was selected on the practice questions. One edit was added: E4, the bridge's forms erased in the last third of the layers only (21–31). M2 also pre-registered a use test restricted to the questions outside the languages group, to answer M1's main limit. The question style was chosen on the practice questions by the testbed's rule ("examples"). As in M1, the plan and the practice results with a "no amendment" record were frozen and pushed before the held-out run.

*Table 9. Round M2 on Llama-3.1-8B-Instruct, held-out questions (round M1's, run once on this model). 56 questions had a single-token bridge; 55 one-hop and 30 two-hop answers were right. The tested edit was fixed in advance (E1).*

| ID | Prediction | Held-out | 95 % Wilson interval | Line | Verdict |
|---|---|---|---|---|---|
| S1 | The testbed's edit (E0) fails the positive control | 20/55 (36 %) | 25–50 % | under 50 % | SUPPORTED |
| S2 | The all-layer edit (E1) passes the positive control | 40/55 (73 %) | 60–83 % | over 50 % | SUPPORTED |
| S3 | Under E1, erasing the unnamed bridge hurts the two-hop answer more than every decoy | 24/30 (80 %) | 63–90 % | over 20 % | SUPPORTED |
| S4 | Under E1, it hurts the two-hop answer more than copying the answer word | 19/29 (66 %) | 47–80 % | over 50 % | UNDECIDED |
| S5 | S3 holds on the questions outside the languages group | 10/11 (91 %) | 62–98 % | over 20 % | SUPPORTED |
| S6 | Erasing in the last third of the layers alone (E4) also hurts more than every decoy | 23/30 (77 %) | 59–88 % | over 20 % | SUPPORTED |
| S7 | Lens reproduces the output and a sham edit changes nothing | 30/30 (100 %) | 89–100 % | over 80 % | SUPPORTED |

*Table 10. Round M2, all five edits on Llama-3.1-8B-Instruct (32 layers). Comparisons as in Table 8. E2 and E3 can also erase the question's clue (for example Lisbon is among Portugal's neighbours), so they are reported but not tested.*

| Edit | Positive control, practice | Positive control, held-out | Use, held-out | Two-hop above copy, held-out |
|---|---|---|---|---|
| E0: forms, layers 0–20 | 6/20 | 20/55 | 16/30 | 13/29 |
| E1: forms, all layers | 12/20 | 40/55 | 24/30 | 19/29 |
| E2: + neighbours, layers 0–20 | 8/20 | 19/55 | 9/30 | 7/29 |
| E3: + neighbours, all layers | 14/20 | 39/55 | 22/30 | 19/29 |
| E4: forms, layers 21–31 only | 14/20 | 41/55 | 23/30 | 19/29 |

Six of seven predictions were supported. The testbed's edit again failed the positive control (20/55, narrowly). E1 passed it (40/55), and erasing the unnamed bridge hurt the two-hop answer more than every decoy in 24/30 questions. This time 30 two-hop answers were right (languages 19, numbers 6, elements 2, animals 3), and outside the languages group the use test held in 10/11. E4 did nearly as well as E1 (23/30; median harm 0.55 against 0.67 nats for E1), so on this model the dependence sits mainly in the last third of the layers.

The comparison with copying the answer word was undecided (19/29). Its failures were almost all in the languages group, and the model's own vocabulary says why: for Llama, the readout direction closest to " Portugal" is " Portuguese". Erasing the bridge across all layers therefore also hurts copying the answer word, and the copying control cannot separate use from a direct effect on the answer. Outside languages, where bridge and answer are different words with different directions, the comparison held in 9 of 10 questions; that split was not pre-registered. Round M2's report is `mindtwin/studies/m2/REPORT_M2.md`.

## 8. Status of the confirmatory study

The confirmatory run on gpt-oss-20b (OpenAI's 24-layer mixture-of-experts open-weight model [14]; 20.9 B parameters, 3.6 B active per token) has not started. The model does not fit in the memory of the machine used for this paper; it runs on the author's laptop, where the monitor has been used informally. The last dev run there stopped at the accuracy gate, which led to Amendment 2; no dev run under Amendment 2 had been reported when this paper was written. Publishing the locked plan before that run is part of the design: anyone can check that the predictions, the analysis and the held-back questions are the ones hashed on 24 December 2026. Round M1 (§7.4) suggests its erasure may be too weak to read P2 and P3; that is a prediction about the locked study, not a change to it. A separate round for gpt-oss with the all-layer and last-third edits (round MG, `mindtwin/studies/mg/`) has been pre-registered and frozen, to run after the confirm run; it repeats round M2 on gpt-oss, and no human decision sits between its practice and held-out runs.

## 9. Discussion

**What the instrument can and cannot show.** A logit-lens reading shows what a state leans towards in the model's own output vocabulary, not what the model "thinks". Removing a readout direction shows that the answer depends on that direction, which related words share. P3 guards against the simplest confound, that erasing "France" just makes "Paris" harder to say. But no result from this design shows how the bridge is computed or that the model "reasons" through it.

**Controls.** The live tool's random-direction controls are weak by construction (§3.3). Raising the bar would mean comparing each poke with other word directions, which is what the testbed does and what P4 measures for the live verdict. Until P4 has been measured on the target model, a "shifted the odds" label on the page is a lead, not a finding.

**Generality.** The engine reads any llama.cpp model with RMS normalisation and an unembedding matrix; gpt-oss and Qwen2 have been run. Quantisation (MXFP4 experts in gpt-oss, Q4_K_M in the Qwen run) changes the states being read, and the lens is applied to the quantised model as it runs.

**What the exploratory run teaches.** Three things in §7 bear on the confirm run. First, I3 is pre-registered as an instrument check, but only I1 and I2 gate the confirm run. If the positive control fails on gpt-oss as it did on Qwen, the erasure cannot be shown to work, and P2 and P3 say nothing either way, whatever their verdicts. We commit now, before that run, to reporting them as uninterpretable in that case; the locked verdict rule itself is unchanged. Second, P5's line can be met by a mirror from one watched layer before the last, which is a low bar; the layer at which mirrors start to succeed (Figure 1) is the more informative number and will be reported with it. Third, the testbed's erasure band stops at two thirds of the depth. On Qwen this edit failed its positive control on both practice and fresh questions, while the same words erased across all layers passed it and detected the bridge's use (§7.4). If the same holds for gpt-oss, the locked study's I3 will fail and its P2 and P3 will be uninterpretable. It should still be run as registered, and a separate pre-registered gpt-oss round with the all-layer edit would answer the question it cannot. Round M2 adds two points (§7.5). The finding replicated on a second model family, where erasing only the last third of the layers did nearly as well. And the copying control loses its force when the bridge's readout direction overlaps the answer's, so that overlap should be measured on gpt-oss before such a round is registered.

**Limitations.** One author wrote the instrument, the questions, the predictions and the analysis. The question set is small and covers five relation types. The simulator in §6 has independent Gaussian noise and no correlation between questions, so real data can be less favourable than its power estimates. The exploratory run uses a different model, the practice questions (which also chose how the questions are put), 12 scored questions, and a switch that bypasses the pre-registered gate. Round M1 used the same small model, and its use result rests mostly on one relation type. Round M2 broadened this to a second family and to other relation types, but its non-language test rests on 11 questions, and its specificity test was undecided. The confirmatory study has not been run.

## 10. Relation to generate–verify–repair

mindtwin is GVR applied to interpretability tooling. The generator is the lens, which proposes what a state means. The verifier is an intervention with matched controls, which decides whether the proposal changes behaviour. Repair is what the user does next: a different layer, a different word, or a stronger control. The same discipline was applied to the tool itself. Its invariants are tests run on the real engine, its analysis was tested on simulated truths before any real data, and its confirmatory study is pre-registered and runs once.

## Availability and use of AI

Code, tests, the pre-registration and the scripts behind every number in this paper are in the repository (`mindtwin/` and `papers/mindtwin/`); Appendix A lists the commands. The instrument, tests and paper were developed with an AI assistant working under the author's direction, and every number was produced by running code, not by the assistant's judgment.

## References

[1] nostalgebraist. interpreting GPT: the logit lens. LessWrong, 2020.

[2] N. Belrose, Z. Furman, L. Smith, D. Halawi, I. Ostrovsky, L. McKinney, S. Biderman, J. Steinhardt. Eliciting Latent Predictions from Transformers with the Tuned Lens. arXiv:2303.08112, 2023.

[3] K. Meng, D. Bau, A. Andonian, Y. Belinkov. Locating and Editing Factual Associations in GPT. NeurIPS 2022; arXiv:2202.05262.

[4] J. Vig, S. Gehrmann, Y. Belinkov, S. Qian, D. Nevo, Y. Singer, S. Shieber. Investigating Gender Bias in Language Models Using Causal Mediation Analysis. NeurIPS 2020.

[5] A. Ghandeharioun, A. Caciularu, A. Pearce, L. Dixon, M. Geva. Patchscopes: A Unifying Framework for Inspecting Hidden Representations of Language Models. ICML 2024; arXiv:2401.06102.

[6] B. Goodwin. Checking What a Latent Thought Means: Generate–Verify–Repair Translation of Neuralese. 2026. `papers/neuralese-translator/` in this repository.

[7] F. Zhang, N. Nanda. Towards Best Practices of Activation Patching in Language Models: Metrics and Methods. ICLR 2024; arXiv:2309.16042.

[8] S. Heimersheim, N. Nanda. How to use and interpret activation patching. arXiv:2404.15255, 2024.

[9] Y. Elazar, S. Ravfogel, A. Jacovi, Y. Goldberg. Amnesic Probing: Behavioral Explanation with Amnesic Counterfactuals. TACL 9, 2021; arXiv:2006.00995.

[10] N. Belrose, D. Schneider-Joseph, S. Ravfogel, R. Cotterell, E. Raff, S. Biderman. LEACE: Perfect linear concept erasure in closed form. NeurIPS 2023; arXiv:2306.03819.

[11] S. Yang, E. Gribovskaya, N. Kassner, M. Geva, S. Riedel. Do Large Language Models Latently Perform Multi-Hop Reasoning? ACL 2024; arXiv:2402.16837.

[12] E. Biran, D. Gottesman, S. Yang, M. Geva, A. Globerson. Hopping Too Late: Exploring the Limitations of Large Language Models on Multi-Hop Queries. EMNLP 2024; arXiv:2406.12775.

[13] B. A. Nosek, C. R. Ebersole, A. C. DeHaven, D. T. Mellor. The preregistration revolution. PNAS 115(11), 2018.

[14] OpenAI. gpt-oss-120b & gpt-oss-20b Model Card. arXiv:2508.10925, 2025.

[15] Qwen Team. Qwen2.5 Technical Report. arXiv:2412.15115, 2024.

[17] Llama Team, AI @ Meta. The Llama 3 Herd of Models. arXiv:2407.21783, 2024.

[16] E. B. Wilson. Probable Inference, the Law of Succession, and Statistical Inference. JASA 22(158), 1927.

## Appendix A. Reproducing every number

All commands run from the repository root. The engine is built by the launcher (`mindtwin/mindtwin`) at llama.cpp `3eb48dc7`; `H` is its working folder.

```
# Table 1: instrument checks on the random-weight model (log: papers/mindtwin/data/tests_tiny_model.log)
python3 mindtwin/tests/tiny.py $H/llama.cpp/models/ggml-vocab-gpt-2.gguf tiny.gguf
python3 mindtwin/tests/test_engine.py  $H/build/engine tiny.gguf
python3 mindtwin/tests/test_probe.py   $H/build/engine tiny.gguf
python3 mindtwin/tests/test_measure.py $H/build/engine tiny.gguf
python3 mindtwin/tests/test_testbed.py $H/build/engine tiny.gguf
python3 mindtwin/tests/test_home.py

# Tables 3-4: operating characteristics (writes papers/mindtwin/sim_results.json; about 7 minutes)
python3 papers/mindtwin/simulate.py 1000

# Table 5: the pre-registered practice run on Qwen2.5-3B-Instruct (stops at the accuracy gate)
mindtwin/testbed dev --home /tmp/q --model qwen2.5-3b-instruct-q4_k_m.gguf

# Table 6 and Figure 1: the same run with the gate skipped, then the summary
mindtwin/testbed dev --any-accuracy --home /tmp/q2 --model qwen2.5-3b-instruct-q4_k_m.gguf
cp /tmp/q2/results/dev.jsonl papers/mindtwin/data/qwen2.5-3b-dev.jsonl
python3 papers/mindtwin/analyse_dev.py

# Tables 7-8: round M1 (pre-registration and order in mindtwin/studies/m1/PREREG_M1.md)
python3 mindtwin/studies/m1/run_m1.py dev     $H/build/engine qwen2.5-3b-instruct-q4_k_m.gguf
python3 mindtwin/studies/m1/run_m1.py heldout $H/build/engine qwen2.5-3b-instruct-q4_k_m.gguf
python3 mindtwin/studies/m1/analyse_m1.py

# Tables 9-10: round M2 (pre-registration and order in mindtwin/studies/m2/PREREG_M2.md)
python3 mindtwin/studies/m2/neighbours_m2.py $H/build/engine Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf   # only to recompute
python3 mindtwin/studies/m2/run_m2.py dev     $H/build/engine Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf
python3 mindtwin/studies/m2/run_m2.py heldout $H/build/engine Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf
python3 mindtwin/studies/m2/analyse_m2.py

# This paper (fills every number from the files above, then renders the PDF) and its checks
python3 papers/mindtwin/build_paper.py
python3 papers/mindtwin/check_paper.py
```

`--any-accuracy` is a switch built into `testbed` for testing; it skips the accuracy gate and nothing else. The raw practice-run file (`data/qwen2.5-3b-dev.jsonl`) is the testbed's own output, copied unchanged.



