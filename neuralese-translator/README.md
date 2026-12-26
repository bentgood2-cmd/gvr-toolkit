# neuralese-translator

**Translate a latent reasoning model's continuous thoughts into English, and accept a translation only when the model's own
behaviour confirms it.**

Latent reasoning models (Coconut, CODI) think in vectors instead of words, so there is no chain of thought to read and no
parallel corpus to learn a translation from. This is GVR applied to that problem. A generator proposes glosses such as
"after step 1, the running value is 7". The verifier is the model itself: it substitutes a re-encoded gloss, intervenes with
alternatives whose effect the gloss predicts, and transplants the latent into other problems chosen to separate the gloss
from every alternative. Repair tries the next candidate, rebuilds prototypes, or abstains. The translator never reads the
true meaning of a latent; that is used only to score it.

When the vocabulary is not given, the translator discovers it: a grammar search over the inputs, learned-table primitives
for concepts no expression describes, and interchange readouts that name an arbitrary concept through the latent after it.

## Results in brief

<!-- HEADLINE:BEGIN -->
With the final verifier, 17,875 of 17,875 accepted glosses on four models were correct, every planted wrong gloss was rejected, and 0–0.47% of correct glosses were rejected. On a chain of three arbitrary random tables (M6), recursive interchange read every latent and translation reached 100% precision at 99.93% coverage. On the released CODI-Llama-3.2-1B (GSM8k), thoughts read a reference intermediate in 88.62% of correctly answered problems, but 0 of 329 such readings passed causal verification when one thought was swapped and 9.12% when every thought showing the value was swapped. Patching latents from a minimally edited twin of the same problem instead reached the predicted answer for 78.49% of readings (all carriers) and 21.51% (one thought): CODI uses those values, stores them redundantly, and encodes them in a problem-dependent way. A gold-free translator, verifying each gloss by twins inside its own problem, accepted 36 glosses on 29.21% of correctly answered problems; 87.5% of the scorable ones match a reference solution step under the same edit. Shared twins with invariance tests raised that to 46.75% for causally verified glosses, all 74 scorable ones matching a reference step, with 86.76% identified up to algebraic equivalence. Editing each occurrence of a number separately then identified 64 of 64 gloss units on a fresh set, but only 81.4% of causally verified glosses matched a reference step; every miss we inspected was a valid route the reference does not take. A replication on a fresh set restored reference-step precision to 44/44 with every unit identified; a route-validity judge (false-positive rate 29.58% on refuted candidates) found all 2 of its misses valid, too few to test. Unchanged, the translator transferred to CODI-GPT2: 133/133 units identified, causal glosses on 54.73% of correct problems, and 36 of 39 reference misses route-valid against a control rate of 31.8%. Run on every problem without the gold-answer gate, it became a monitor: answers were right 63.28% of the time when it verified a thought and 35.66% otherwise, and 95.16% of the thoughts it verified on wrong answers were valid partial results. With negative evidence the monitor's AUROC rose to 0.71, and at equal reference-solution length a verified thought multiplied the odds of a correct answer by 4.8 (95% CI 2.4–9.8). On SVAMP, which has distractor numbers, 57.25% of the thoughts verified on CODI-GPT2's wrong answers used a number the question never needed, against 5.49% on right answers (75% against 20% on CODI-Llama). A gold-free unit check for those numbers did not transfer to fresh problems (mismatches on 20% of verified units on wrong answers against 22.22% on right ones). Repaired with a dependency parser, it pointed the right way (18.18% against 10.81%) but flagged too few thoughts to confirm. With a WordNet category lexicon added, on the last fresh set it flagged 27.5% of verified units on wrong answers and 0% on right ones. An inserted irrelevant sentence flipped 79.49% of CODI-GPT2's solved GSM8k problems to wrong answers; its verified thoughts often took up the inserted number, but the signals separated flipped from intact answers only weakly. On a third released model trained by a different method (Coconut), the frozen translator identified 168/168 gloss units and rejected every decoy, but the gold-free monitor did not transfer (AUROC 0.58). A monitor built for Coconut from positive evidence held on fresh problems: at equal solution length an explained thought multiplied the odds of a correct answer by 3.6, and with one lens feature its AUROC was 0.71. Run unchanged on SVAMP, out of distribution, that monitor held (AUROC 0.81 against 0.73 for difficulty), and 29.91% of Coconut's verified thoughts on wrong answers used a needless number, against 3.74% on right ones. On Coconut's last fresh problems the monitor held on both datasets, but answers could not be repaired from the thoughts: the right answer was in a thought on only 8.11% (GSM8k) and 13.99% (SVAMP) of wrong answers, and answering with a verified thought value broke 25 GSM8k answers and fixed 0. On fresh GSM-Plus text, answering only when the monitor found support raised accuracy from 35.75% to 48.6% for Coconut and from 40.75% to 72.92% for CODI-GPT2 (on 24% of items), but neither monitor flagged unanswerable questions. Two toy models whose thoughts were made nearly isotropic with LeJEPA's SIGReg, one also with its lens trained to chance, were translated with 4,454 of 4,454 and 4,478 of 4,479 accepted glosses correct; a linear probe still read their thoughts, so isotropy hides nothing. A26's one false acceptance came from a transplant decided by a single unlucky host; a uniqueness rule removes it, and on all eight toy models it matched the transplant verifier exactly (35,828 of 35,829 accepted glosses correct). The two other scored errors since A26 were thoughts the model left uncomputed because a later multiplication by 0 erased them. A fourth released model, CoLaR, trained by compressing written reasoning into latents, was translated with every gloss unit identified (91/91) and every decoy rejected, and Coconut's monitor transferred to it (within-stratum AUROC 0.77 against 0.60 for CODI's); only 38.24% of its verified glosses matched a reference result, because its thoughts also hold the question's numbers. On SVAMP, CoLaR's verified thoughts on wrong answers used a needless number 34.09% of the time against 3.7% on right ones, so the distractor finding holds on all four released models; an operand-aware concept measure reached 95.65%, and selective answering gave 67.61% accuracy against 8.62% when abstaining. Prompted to compress more reasoning into each thought, CoLaR lost accuracy (25.5% against 44%) and lens readability, but every gloss unit was still identified and every decoy rejected; two predictions revised on a too-small development sample failed. On CoLaR as well, the monitor did not flag unanswerable questions (AUROC 0.58), while selective answering on fresh GSM-Plus text gave 53.85% accuracy against 25.71% when abstaining. 183 of 211 pre-registered predictions held; the 28 falsified ones (P3, P5, H5, J2, J3, J6, K7, L2, L3, L4, M2, N3, O1, U1, U2, V1, V2, W4, Y2, Y4, Y5, Y6, Z6, Z7, R7, CL4, SP4, SP5) are reported as such.
<!-- HEADLINE:END -->

<!-- RESULTS:BEGIN -->
| Round | Model | Coverage | Precision | Wrong glosses caught (random) | Correct glosses rejected | Predictions held |
|---|---|---|---|---|---|---|
| A0 | M1 | 100% (4,500/4,500) | 100% (4,500/4,500) | 98.64% | 0% | 7/9 |
| A1 | M2 | 98.75% (4,417/4,473) | 100% (4,417/4,417) | 100% | 1.25% | 6/6 |
| A2 | M3 | 98.98% (4,454/4,500) | 100% (4,454/4,454) | 100% | 1.02% | 6/6 |
| A3 | M4 | 98.5% (4,344/4,410) | 100% (4,344/4,344) | 100% | 1.47% | 6/6 |
| A4 | M5 | 97.55% (4,372/4,482) | 99.68% (4,358/4,372) | 98.55% | 2.45% | 6/6 |
| A5 | M2 | 99.82% (4,483/4,491) | 100% (4,483/4,483) | 100% | 0.18% | 5/5 |
| A5 | M3 | 100% (4,500/4,500) | 100% (4,500/4,500) | 100% | 0% |  |
| A5 | M4 | 99.53% (4,419/4,440) | 100% (4,419/4,419) | 100% | 0.47% |  |
| A5 | M5 | 99.93% (4,473/4,476) | 100% (4,473/4,473) | 100% | 0.07% |  |
| A6 | M6 | 99.93% (4,488/4,491) | 100% (4,488/4,488) | 100% | 0.07% | 7/7 |
| A26 | M7 | 99.38% (4,454/4,482) | 100% (4,454/4,454) | 100% | 0.85% | 8/8 |
| A26 | M8 | 99.8% (4,479/4,488) | 99.98% (4,478/4,479) | 100% | 0.2% |  |
<!-- RESULTS:END -->

Every round was pre-registered before its code existed, frozen by SHA-256, and scored once on a fresh held-out set. The
exact-ground-truth translation results are on eight toy latent reasoners (~0.8 M parameters each) trained here; the released
CODI-Llama-3.2-1B (`codi/`), CODI-GPT2 (`codi_gpt2/`) and Coconut-GPT2 (`coconut/`) were translated gold-free and scored against
reference solutions.

## Quick start

```bash
pip install torch numpy scikit-learn
cd neuralese-translator
python3 harness/verify_manifests.py                                        # check every freeze
python3 harness/score6.py heldout7 results/model_table3.pt table3 m6        # reproduce the final round (~3 min, CPU)
```

Rounds A7–A31 ran on released models in a workspace at `/home/claude`. To check their freezes and re-run their held-out
analyses from the stored model outputs, see [`reproduce/REPRODUCE.md`](reproduce/REPRODUCE.md).

## Layout

| Path | What it is |
|---|---|
| `harness/` | Model, training, translator, verifier, discovery, growth, interchange, scorers, regression tests. |
| `data/` | Dev set and the seven held-out sets (1,500 problems each). |
| `results/` | Model checkpoints, frozen dev states, training logs, every results file. |
| `PREREG.md`, `PREREG_AMENDMENT_*.md` | The pre-registrations, one per round. |
| `MANIFEST*.sha256` | SHA-256 freezes (pre-registration and confirmatory). |
| `DEVIATIONS.md` | Deviations from pre-registration, recorded before the affected held-out run. |
| `REPORT.md` | The running report written during the rounds. |
| `codi/` | Rounds A7–A12 on the released CODI-Llama-3.2-1B (GSM8k): causal audit, twin interchange, gold-free translators, route validity. |
| `codi_gpt2/` | Rounds A13–A15 on the released CODI-GPT2: transfer of the frozen translator and route judge; a gold-free monitor, controlled for difficulty. |
| `svamp/` | Round A16: the frozen monitor on SVAMP with both models; distractor numbers in verified thoughts. |
| `svamp_units/` | Round A17: a gold-free unit check for distractor numbers (did not transfer to fresh problems). |
| `svamp_units_pos/` | Round A18: the unit check repaired with a dependency parser (right direction, too few flags to confirm). |
| `svamp_units_lex/` | Round A19: the unit check with a WordNet category lexicon (separates wrong from right answers on the last fresh set). |
| `gsmplus/` | Round A20: inserted distractor sentences (GSM-Plus) on CODI-GPT2; flips and distractor uptake. |
| `coconut/` | Rounds A21–A22 on a third released model trained by a different method (Coconut, GPT-2): model adapter and runner; a Coconut monitor. |
| `coconut_svamp/` | Round A23: Coconut's frozen monitor on SVAMP, out of distribution. |
| `coconut_repair/` | Round A24: Coconut's monitor on the last fresh problems of both datasets; answer repair from verified thoughts. |
| `gsmplus_selective/` | Round A25: selective answering with each model's monitor on fresh GSM-Plus text; unanswerable questions. |
| `sigreg/` | Round A26: toy models with isotropic thoughts (LeJEPA's SIGReg), with and without an obfuscated lens. |
| `uniqueness/` | Round A27: diagnosis of A26's false acceptance; the uniqueness rule on all eight toy models. |
| `colar/` | Round A28: a fourth released model (CoLaR, trained by compression), with a translator loop for variable thought counts. |
| `colar_svamp/` | Round A29: CoLaR on SVAMP: distractors, an operand-aware concept measure, selective answering. |
| `colar_speed5/` | Round A30: CoLaR at thinking speed 5 (compression as a stress). |
| `colar_gsmplus/` | Round A31: CoLaR on GSM-Plus: the answerability blind spot, selective answering. |
| `docs/` | Architecture, method, user guide, API reference, evaluation, reproducibility. |
| `CHANGELOG.md` | One version per round. |

The paper, *Checking What a Latent Thought Means*, is in [`papers/neuralese-translator/`](../papers/neuralese-translator/)
([Markdown](../papers/neuralese-translator/neuralese-translator-paper.md), [PDF](../papers/neuralese-translator/neuralese-translator-paper.pdf)).

## Related: mindtwin

[`mindtwin/`](../mindtwin/) is a live monitor for an ordinary model that reasons in text (gpt-oss-20b). It reads each
layer with a logit lens and lets you poke a dormant twin of the model while it talks. It follows the same rule as the
translator: a reading counts only when an intervention confirms it against matched controls. It shares no code with the
translator.

## Design references

The latent reasoner follows the Coconut design (facebookresearch/coconut: a continuous thought is the last-layer hidden
state of the previous position, fed back as the next input; staged curriculum). Generator G follows CODI's
`probe_latent_token.py` (top-k decoding of latent tokens). No code from either project is included.

## Licence

Proprietary, all rights reserved; see [`LICENSE`](LICENSE).
