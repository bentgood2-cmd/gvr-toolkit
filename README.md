<div align="center">

# GVR: Generate → Verify → Repair

**A model proposes. Independent oracles decide.**

[![Tests](https://github.com/bentgood2-cmd/gvr-toolkit/actions/workflows/tests.yml/badge.svg)](https://github.com/bentgood2-cmd/gvr-toolkit/actions/workflows/tests.yml)
[![Site](https://img.shields.io/badge/site-interactive%20explainer-0a7ea4)](https://bentgood2-cmd.github.io/gvr-toolkit/)
[![Papers](https://img.shields.io/badge/papers-7-4c1)](#papers)
[![Python](https://img.shields.io/badge/python-3.10%2B-3776ab)](gvr-toolkit/pyproject.toml)
[![Licence](https://img.shields.io/badge/licence-all%20rights%20reserved-lightgrey)](LICENSE)

[Site](https://bentgood2-cmd.github.io/gvr-toolkit/) · [Components](#components) · [Results](#results) · [Evidence standard](#evidence-standard) · [Quick start](#quick-start) · [Papers](#papers) · [Citing](#citing)

</div>

GVR never takes a model's word for its own output. Every candidate (a code fix, a proof explanation, a reading of a
hidden thought) must pass tiered external oracles before it is accepted. A mutation gate then perturbs accepted
answers to measure how much the oracles actually pin down, and triage separates harmless equivalent rewrites from real
gaps in the checks. Where the generator is affine, GVR can also prove that no fix exists within its reach.

> The generator decides which answers are *reachable*; the verifier decides which are *trustworthy*. A weak verifier
> doesn't just miss errors. It manufactures false confidence.

```mermaid
flowchart LR
    G[Generator<br/>a language model] -->|candidate| V{Tiered oracles}
    V -->|fails: counterexample| R[Repair]
    R --> G
    V -->|passes| M[Mutation gate<br/>and triage]
    M --> D[Accept, escalate to a human,<br/>or certify no fix is in reach]
```

## Components

| | What it does | Version | Read more |
|---|---|---|---|
| [**gvr-toolkit**](gvr-toolkit/) | The core Python package: verifier tiers, repair loop, mutation gate and triage, pre-registered instruments, `LLMGenerator`, cost-ordered check cascades and mechanical limit checks. | 0.5.2 | [Docs](gvr-toolkit/docs/README.md) · [Findings](gvr-toolkit/docs/FINDINGS.md) |
| [**lean-humanizer**](lean-humanizer/) | Turns Lean 4 tactic proofs into step-by-step English and certifies every step against Lean itself and an independent second kernel. Certificates can be re-checked without Lean. | 0.5.4 | [Docs](lean-humanizer/docs/README.md) · [Evidence](lean-humanizer/stress_test/INDEX.md) |
| [**neuralese-translator**](neuralese-translator/) | Translates a latent reasoning model's continuous thoughts into English and accepts a reading only when the model's own behaviour under intervention confirms it. | 0.34.0 | [Docs](neuralese-translator/docs/README.md) · [Evidence](neuralese-translator/docs/EVALUATION.md) · [Reproduce](neuralese-translator/reproduce/REPRODUCE.md) |
| [**argot**](argot/) | Learns a programming language from a model's continuous thoughts. Programs run on the model, faulty instructions can be found and repaired in its weights, and states can be passed between models. | | [README](argot/README.md) · [Latest round](argot/ask/README.md) |
| [**mindtwin**](mindtwin/) | A live layer-by-layer monitor for a local model, with a dormant twin to poke while it talks. A poke counts only when it beats random nudges of the same size. Runs gpt-oss-20b on the CPU through llama.cpp. | 0.1.0 | [README](mindtwin/README.md) · [Studies](mindtwin/studies/) |
| [**gvr-live**](gvr-live/) | Self-hostable demo: a model repairs real QuixBugs bugs while GVR verifies, gates and triages each fix in a sandbox, streaming every step. | | [Deploy](gvr-live/DEPLOY.md) |
| [**site**](site/) | The [interactive explainer](https://bentgood2-cmd.github.io/gvr-toolkit/), with replays of recorded AI repair runs, and the [Argot demo](https://bentgood2-cmd.github.io/gvr-toolkit/argot/). | | [Source](site/) |

## Results

Each number links to the document that reports it. Predictions that failed are reported as falsified.

| Component | Result | Evidence |
|---|---|---|
| **Code repair** | Six real QuixBugs bugs, six AI fixes. Every fix passed the benchmark tests and 300 comparisons with a correct version, yet the mutation gate escalated four of six: the tests left real behaviour unchecked. | [Site](https://bentgood2-cmd.github.io/gvr-toolkit/) |
| **Instruments** | Six claims tested against rules fixed before any run. One was refuted; four tools were admitted (sampled strength with exact intervals, an invariance probe, impossibility certificates, spec ablation). | [Report](gvr-toolkit/experiments/vpvnp/REPORT.md) |
| **Fused oracles** | Ten studies. On structured errors, cheap checks caught 11 %; one independent check lifted that to 96 %. Taking every parameter to zero caught 98 % of planted dropped terms, against 61 % for limits chosen by hand. | [Studies](gvr-toolkit/experiments/fused_oracle/) · [Paper](papers/fused-oracle-paper.md) |
| **Lean proofs** | Ten rounds on real Lean core and Mathlib proofs. Over 722 fresh Mathlib theorems, honest deterministic narrations were never rejected and planted faults were caught at 89–100 % per fault type. The independent kernel agreed with Lean on 487 of 487 theorems. 48 of 57 predictions held, 7 were falsified, 2 could not be run. | [Index](lean-humanizer/stress_test/INDEX.md) · [Paper](papers/lean-humanizer/lean-humanizer-paper.md) |
| **Latent reasoning** | Thirty-two rounds on eight toy latent reasoners and four released models (CODI-Llama, CODI-GPT2, Coconut, CoLaR). With the transplant verifier, 17,875 of 17,875 accepted glosses on four toy models were correct and every planted wrong gloss was rejected. On CODI-GPT2 at equal difficulty, a verified thought multiplies the odds of a correct answer by 4.8. 183 of 211 predictions held. | [Evaluation](neuralese-translator/docs/EVALUATION.md) · [Paper](papers/neuralese-translator/neuralese-translator-paper.md) |
| **A language from thoughts** | Eighteen rounds on toy models, small text agents and released models (CODI-GPT2, Coconut, Othello-GPT, Qwen2.5-1.5B). In Othello-GPT, with no board given, it found the colours of 35 of the 36 inner squares, and flipping a disc in the model's thought gave exactly the right legal moves 95.1% of the time. The same method found no colours in a sister model trained on human games, where even a probe told the board reads them poorly. With the first model's language on loan and a confidence on every part, it then read 90.7% of that model's scored discs and removed 30.6% of its illegal favourite moves. Left to teach itself from that model, it learned the model's own mistaken rules instead of the real ones, which became a readable bug report: that model often flips discs without checking that the line is closed. Qwen2.5-1.5B showed no running state to read; with Argot keeping the state, its answers on five-sentence stories rose from 56% to 99%, though a second model gained much less. When the model itself translated ordinary sentences into Argot, 72% of people were placed correctly after five sentences, against 42% for the model alone. On further stories, checking each translation against renamed copies of itself raised this from 76% to 83%; it removes random slips, not consistent misunderstandings. Asking a simulated person about 14 of 38 doubtful wordings, once each, raised a harder set from 68% to 94%. In made-up worlds of 48,000 states, the language learned from 3,000 thoughts found a hidden switch no question mentions, and wrote programs from a goal alone that worked in 598 of 600 cases. 122 of 146 predictions held in the completed locked tests of rounds 2 to 18; round 1 failed, and Coconut was refused at its first attempt. | [Rounds](argot/README.md) · [Paper](papers/argot/argot-paper.md) |
| **Model internals** | On Qwen2.5-3B, all six predictions held: the original erasure failed its positive control (5/53), an all-layer erasure passed it (39/53), and erasing the unnamed middle step then hurt the answer more than every decoy (25/26). On Llama-3.1-8B, six of seven held; the specificity test was undecided. The gpt-oss-20b round is frozen and ready to run. | [M1](mindtwin/studies/m1/REPORT_M1.md) · [M2](mindtwin/studies/m2/REPORT_M2.md) · [Paper](papers/mindtwin/mindtwin-paper.md) |
| **Self-audit** | Thirty-eight errors caught in this project's own verifiers, most by falsification probes and fourteen by two independent audit agents that saw the code but none of the reasoning. | [Findings](gvr-toolkit/docs/FINDINGS.md) |

## Evidence standard

Each study follows the same protocol, so a reader can check a result without trusting the author:

1. **Pre-register.** Numbered, directional predictions and the rule that decides each one are written down before any
   measurement.
2. **Freeze.** The plan, the data and the code are hashed into SHA-256 manifests before the run.
3. **Split.** Changes are made on development data only. The held-out set is run once, on the frozen version.
4. **Report.** Each prediction is supported or falsified, with its interval. A falsified prediction stays falsified;
   the tempting fix is listed as future work.

[Continuous integration](.github/workflows/tests.yml) runs every component's tests on every change:
- **gvr-toolkit:** on Python 3.10 and 3.13.
- **lean-humanizer:** all 137 tests, against a real Lean 4.36.0 and the independent second kernel.
- **mindtwin:** builds its engine at the pinned llama.cpp commit and checks the locked and frozen manifests first.
- **argot:** the 26 tests that need no released checkpoint, and the hashes of the frozen rounds 10 to 18.
- **neuralese-translator:** runs in a workspace that its [reproduction kit](neuralese-translator/reproduce/REPRODUCE.md)
  rebuilds from public, hash-pinned downloads. Three of its 19 tests re-run a bfloat16 model and reproduce its frozen
  outputs only with particular CPU instructions (one needs AMX), so on runners without them they are skipped by name.
  All 19 pass on a CPU with AMX. The kit also verifies all
  51 freezes.

## Quick start

```bash
pip install "./gvr-toolkit[dev]"              # dev adds pytest, hypothesis and mpmath
python -m pytest -q gvr-toolkit/tests         # 50 tests
gvr-demo all                                  # the four domain studies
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

Each component has its own setup: [lean-humanizer](lean-humanizer/README.md),
[neuralese-translator](neuralese-translator/README.md), [mindtwin](mindtwin/README.md).

## Papers

| Paper | Topic | |
|---|---|---|
| *Checking What a Latent Thought Means* | Neuralese translation, 32 pre-registered rounds | [Markdown](papers/neuralese-translator/neuralese-translator-paper.md) · [PDF](papers/neuralese-translator/neuralese-translator-paper.pdf) |
| *Checking What a Proof Explanation Claims* | Lean 4 humanizer, 10 pre-registered rounds | [Markdown](papers/lean-humanizer/lean-humanizer-paper.md) · [PDF](papers/lean-humanizer/lean-humanizer-paper.pdf) |
| *Argot: A Programming Language Learned From a Model's Thoughts* | Reading, writing and repairing latent reasoning, 18 pre-registered rounds | [Markdown](papers/argot/argot-paper.md) · [PDF](papers/argot/argot-paper.pdf) |
| *mindtwin: A Live Layer-by-Layer Monitor with a Dormant Twin* | Model internals and a test of hidden middle steps | [Markdown](papers/mindtwin/mindtwin-paper.md) · [PDF](papers/mindtwin/mindtwin-paper.pdf) |
| *Fused Oracles: Cross-Checking Code, Mathematics and Physics* | Independent checks, ten studies | [Markdown](papers/fused-oracle-paper.md) · [PDF](papers/fused-oracle-paper.pdf) |
| *One Quotient, Two Maps* | Generation and verification over an equivalence structure; the oracle gradient | [Markdown](papers/paper.md) · [PDF](papers/oracle-gradient-paper.pdf) |
| *Enumerating the Distinct Set Partitions of a Multiset* | An output-sensitive generator for `more-itertools` | [Markdown](papers/paper2.md) · [PDF](papers/multiset-partitions-paper.pdf) |

The full project report is in [`report/`](report/generate-verify-repair.pdf).

## Repository layout

```
gvr-toolkit/           core package, docs, experiments
lean-humanizer/        Lean 4 proof humanizer, stress-test rounds
neuralese-translator/  latent-reasoning translator, rounds A0–A31, reproduction kit
argot/                 language learned from latent thoughts, rounds 1–18
mindtwin/              live monitor, locked testbed, studies M1, M2, MG
gvr-live/              self-hostable repair demo
site/                  interactive explainer (GitHub Pages)
papers/                papers with sources and PDFs
report/                full project report
```

## Citing

GitHub's **Cite this repository** button (from [`CITATION.cff`](CITATION.cff)) gives APA and BibTeX. In BibTeX:

```bibtex
@software{goodwin_gvr_2026,
  author = {Goodwin, Brett},
  title  = {{GVR}: Generate, Verify, Repair},
  year   = {2026},
  url    = {https://github.com/bentgood2-cmd/gvr-toolkit}
}
```

## How AI was used

A language model fills GVR's generator slot, and its output is judged only by external oracles. The toolkit,
experiments and site were developed with an AI assistant working under the author's direction, and the same
verification discipline was applied to that work.

## Licence

Copyright © 2026 Brett Goodwin. **All rights reserved.** The source is visible here for review. No use, copying,
modification or redistribution is permitted without written permission. See [LICENSE](LICENSE). Third-party material
keeps its own licence: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

Licensing enquiries: [github.com/bentgood2-cmd](https://github.com/bentgood2-cmd)
