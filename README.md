# GVR: Generate → Verify → Repair

**Trust AI-written code fixes only when they prove it.**

An AI model proposes a fix. GVR never takes the model's word for it: every candidate
has to pass tiered external oracles. A mutation gate then perturbs the accepted fix to
measure how much those oracles actually pin down, and triage separates harmless
equivalent rewrites from real gaps in the tests. Where the generator is affine, GVR can
also prove that no fix exists within its reach.

> The generator decides which answers are *reachable*; the verifier decides which are
> *trustworthy*. A weak verifier doesn't just miss errors. It manufactures false confidence.

## What's here

| Folder | What it is |
|---|---|
| [`gvr-toolkit/`](gvr-toolkit/) | The Python package (0.5.2): verifier tiers, repair loop, mutation gate and triage, the four 0.2.0 instruments, `LLMGenerator`, cost-ordered check cascades and mechanical limit checks. Docs in [`gvr-toolkit/docs/`](gvr-toolkit/docs/); the fused-oracle studies in [`gvr-toolkit/experiments/fused_oracle/`](gvr-toolkit/experiments/fused_oracle/). |
| [`lean-humanizer/`](lean-humanizer/) | GVR applied to formal mathematics (0.5.4): turns Lean 4 tactic proofs into step-by-step English and certifies each step against Lean itself — the kernel, Lean's own goal states, in-place formula and hypothesis probes, and an independent second kernel (nanoda). A hash-sealed snapshot lets anyone re-check a certificate without Lean. Documentation: [`docs/`](lean-humanizer/docs/README.md). Evidence: [`stress_test/INDEX.md`](lean-humanizer/stress_test/INDEX.md). |
| [`neuralese-translator/`](neuralese-translator/) | GVR applied to latent reasoning (0.34.0): translates a latent reasoning model's continuous thoughts into English glosses and accepts a gloss only when the model's own behaviour confirms it — substitution, informative interventions and transplanting the latent into other problems. Discovers the vocabulary when it is not given (grammar search, learned-table primitives, interchange readouts). Documentation: [`docs/`](neuralese-translator/docs/README.md). Evidence: [`docs/EVALUATION.md`](neuralese-translator/docs/EVALUATION.md). Reproduction: [`reproduce/REPRODUCE.md`](neuralese-translator/reproduce/REPRODUCE.md). |
| [`mindtwin/`](mindtwin/) | A live monitor for a local language model (0.1.0): shows each word being chosen layer by layer, lets you poke a dormant twin of the model while it talks, and counts a poke only when it beats random nudges of the same size. Includes a pre-registered testbed, not yet run on a trained model, that asks whether a hidden middle step exists and whether the answer depends on it. Runs gpt-oss-20b on the CPU through llama.cpp. See [`mindtwin/README.md`](mindtwin/README.md). |
| [`gvr-live/`](gvr-live/) | Hosted demo: a model repairs real QuixBugs bugs while GVR verifies, gates and triages each fix in a sandbox, streaming every step. See [`DEPLOY.md`](gvr-live/DEPLOY.md). |
| [`site/`](site/) | The interactive explainer site (published with GitHub Pages) and the recorded AI repair runs behind its replays. Rerun the recording with `python -I site/record_runs.py`. |
| [`papers/`](papers/) | *mindtwin: A Live Layer-by-Layer Monitor with a Dormant Twin* ([Markdown](papers/mindtwin/mindtwin-paper.md), [PDF](papers/mindtwin/mindtwin-paper.pdf)), *Checking What a Latent Thought Means* (the neuralese-translator paper; [Markdown](papers/neuralese-translator/neuralese-translator-paper.md), [PDF](papers/neuralese-translator/neuralese-translator-paper.pdf)), *Checking What a Proof Explanation Claims* (the lean-humanizer paper; [Markdown](papers/lean-humanizer/lean-humanizer-paper.md), [PDF](papers/lean-humanizer/lean-humanizer-paper.pdf)), *Fused Oracles: Cross-Checking Code, Mathematics and Physics* ([Markdown](papers/fused-oracle-paper.md), [PDF](papers/fused-oracle-paper.pdf)), *One Quotient, Two Maps* (the oracle-gradient paper) and *Direct Enumeration of the Distinct Partitions of a Multiset*, with sources and PDFs. |
| [`report/`](report/) | The full project report (PDF) and its build scripts. |

## Results in brief

- **Six real bugs, six AI fixes.** On QuixBugs, every AI fix passed the benchmark
  tests and 300 comparisons with a correct version. The gate still escalated four of
  six, because the tests left real behaviour unchecked.
- **Pre-registered instruments.** Version 0.2.0 tested six claims against rules fixed
  before any run. One claim was refuted. Four tools were admitted: sampled strength with
  exact intervals, an invariance probe, impossibility certificates and spec ablation.
  See [`gvr-toolkit/experiments/vpvnp/REPORT.md`](gvr-toolkit/experiments/vpvnp/REPORT.md).
- **Fused oracles, ten pre-registered studies.** Checks catch errors only when they draw on different
  sources of truth: on structured errors, cheap checks caught 11 % and one independent check lifted that to
  96 %. Real model errors were rare (8 in 1,022 answers and functions). Limits chosen by hand caught 61 % of
  planted dropped terms; taking every parameter to zero caught 98 %, even with a model rather than a reference
  supplying the reduced answers. See [`experiments/fused_oracle/`](gvr-toolkit/experiments/fused_oracle/) and
  the [paper](papers/fused-oracle-paper.md).
- **Thirty-eight caught verifier errors.** Every one was in this project's own tooling. Most were found by a
  falsification probe and one was spotted in a model's code; the last fourteen were found by two independent
  audit agents that saw the code but none of the reasoning. All are documented in
  [`FINDINGS.md`](gvr-toolkit/docs/FINDINGS.md).
- **Lean Humanizer: ten pre-registered rounds on real Lean core and Mathlib proofs.** Across the last four
  held-out tiers of fresh Mathlib theorems (722 theorems), honest deterministic narrations were never rejected,
  and planted faults were caught at 89–100 % per fault type. The independent kernel agreed with Lean on all 487
  theorems it checked. Of 57 predictions in Tiers A–H, 48 held, 7 were falsified (each reported as such) and 2
  could not be run. Tier Q put the deployment model (qwen2.5-coder 7B) through the loop on 60 fresh theorems: no
  crash, every answer valid. Its own text was certified on 22/60 (the prediction was ≥ 50 %, so it is reported as
  falsified), and its repairs fixed 1 of 39 flagged answers. The human faithfulness audit is still open. See
  [`lean-humanizer/stress_test/INDEX.md`](lean-humanizer/stress_test/INDEX.md).
- **Neuralese translator: thirty-two pre-registered rounds, eight toy latent reasoners and four released models.** The translator never reads what a latent means; the model's behaviour under intervention is the verifier. With the transplant verifier, 17,875 of 17,875 accepted glosses on four models were correct and every planted wrong gloss was rejected; in the final round it read a chain of three arbitrary random tables with 4,488 of 4,488 glosses correct. Discovery recovered every model's hidden algorithm, including concepts no expression describes. On the released CODI-Llama-3.2-1B, latents copied from other problems almost never carried their value (0 of 329 with one thought swapped, 9 % with all), but latents from a minimally edited twin of the same problem moved the answer exactly as predicted 78 % of the time: CODI uses the values its thoughts show, stores them redundantly and encodes them per problem. A gold-free translator built on that, verifying each gloss inside its own problem, accepted 36 glosses on 29 % of problems, 87.5 % of them matching a human solution step; shared twins with invariance tests then raised causally verified coverage to 46.75 %, with all 74 scorable glosses matching; occurrence-level edits identified 64/64 gloss units on a further set, where reference-solution precision fell to 81.4 %; by our post-hoc reading, every miss is a valid route the reference does not take. A replication on a fresh set restored precision to 44/44, and the frozen translator transferred unchanged to CODI-GPT2 (133/133 units identified; 36 of 39 reference misses route-valid against a 31.8 % control rate); run without the gold gate it is a monitor, with answers right 63.28 % of the time when it verifies a thought and 35.66 % when it does not; with negative evidence its AUROC is 0.71, and at equal problem difficulty a verified thought multiplies the odds of a correct answer by 4.8. On SVAMP, 57.25 % of the thoughts verified on CODI-GPT2's wrong answers used a number the question never needed, against 5.49 % on right answers; a gold-free unit check for those numbers did not transfer to fresh problems, and after a parser and a WordNet category lexicon were added it flagged 27.5 % of verified thoughts on wrong answers and none on right ones in a final fresh test. One inserted irrelevant sentence (GSM-Plus) flipped 79.49 % of CODI-GPT2's solved problems to wrong answers, and the monitor separated those only weakly. On a third released model trained by a different method (Coconut), the translator identified every gloss unit and rejected every decoy, but the CODI monitor did not transfer; a monitor built for Coconut from positive evidence did (odds ratio 3.6 at equal difficulty), and it held unchanged on SVAMP, out of distribution (AUROC 0.81 against 0.73 for difficulty). The translator monitors but does not repair: on Coconut's wrong answers the right answer is rarely in a thought (8–14 %), and answering with a verified thought value broke 25 GSM8k answers and fixed none. Used for selective answering on fresh GSM-Plus text, the monitor raised CODI-GPT2's accuracy from 40.75 % to 72.92 % on the quarter of questions it answered, but neither model's monitor flags questions that cannot be answered. Toy models whose thoughts were made isotropic with LeJEPA's SIGReg were translated as well as the rest, and a linear probe still read their values: isotropy hides nothing. The one false acceptance since A5 was a single unlucky transplant host, now removed by a uniqueness rule; the other scored errors were thoughts the model left uncomputed because a later ×0 erased them. A fourth released model, CoLaR (trained by compression), was translated with every gloss unit identified and every decoy rejected, and Coconut's monitor transferred to it; on SVAMP its verified thoughts on wrong answers used needless numbers (34 % vs 4 % on right answers), so that finding holds on all four released models. Compressing more reasoning into each thought costs CoLaR accuracy and readability but not the soundness of translation, and no model's monitor flags unanswerable questions. 183 of 211 predictions held; 28 were falsified and reported as such. Translation results are on toy models (~0.8 M parameters). See [`neuralese-translator/`](neuralese-translator/) and the [paper](papers/neuralese-translator/neuralese-translator-paper.md).

## Quick start

```bash
pip install "./gvr-toolkit[dev]"               # dev adds pytest and hypothesis
python -m pytest -q gvr-toolkit/tests          # 50 tests
gvr-demo all                                   # the four domain studies
```

```python
from gvr import ReferenceVerifier, Generator, repair, certify_affine

class G(Generator):
    def propose(self, buggy, ce):
        yield from range(-10, 11)                    # candidates c for f(x) = x + c

v = ReferenceVerifier(lambda x: x + 3, lambda c, x: x + c, lambda n: range(n), n=20)
print(repair(0, G(), v).candidate)                   # 3

xs = range(5)                                        # can this family ever reach x + 12?
print(certify_affine([[1] for _ in xs], list(xs), [x + 12 for x in xs], box=10).status)  # IMPOSSIBLE
```

## How AI was used

A language model fills GVR's generator slot. Its output is judged only by external
oracles. The toolkit, experiments and site were developed with an AI assistant working
under the author's direction, and the same verification discipline was applied to that
work.

## Licence

Copyright © 2026 Brett Goodwin. **All rights reserved.** The source is visible here for
review. No use, copying, modification or redistribution is permitted without written
permission. See [LICENSE](LICENSE). Third-party material keeps its own licence:
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

Licensing enquiries: [github.com/bentgood2-cmd](https://github.com/bentgood2-cmd)
