# gvr-toolkit — Generate → Verify → Repair

A small, documented framework for **trustworthy automated improvement**, and a set of
studies that stress it across four domains of decreasing oracle strength.

> The generator decides which answers are *reachable*; the verifier decides which are
> *trustworthy*. A weak verifier does not merely miss errors — it manufactures false
> confidence. So verification is first-class and tiered.

## Install

```bash
pip install .            # core + four domain studies (numpy, scipy)
pip install ".[viz]"     # + matplotlib, markdown  (charts, docs rendering)
pip install ".[dev]"     # + pytest
```

See [docs/INSTALL.md](docs/INSTALL.md).

## Quickstart

```python
from gvr import ReferenceVerifier, Generator, repair

ref  = lambda x: x + 3
run  = lambda c, x: x + c
samp = lambda n: range(n)

class G(Generator):
    def propose(self, buggy, ce):
        yield from range(-10, 11)

result = repair(0, G(), ReferenceVerifier(ref, run, samp, n=20))
print(result.fixed, result.candidate)   # True 3
```

Run the four domain studies:

```bash
gvr-demo all            # or: gvr-demo physics
python -m gvr.cli ethics
```

More in [docs/QUICKSTART.md](docs/QUICKSTART.md) and the full API in
[docs/API.md](docs/API.md).

## The four tiers

| Verifier | Checks | Strength |
|---|---|---|
| `ReferenceVerifier` | candidate == trusted reference, over sampled inputs | pins the answer (where a reference exists) |
| `MetamorphicVerifier` | relations the answer must satisfy | necessary, not sufficient — can only reject |
| `ConsensusVerifier` | independent verifiers must agree | detects disagreement, not truth |
| `gate` + `triage` | mutate the fix; do the verifiers still accept it? | measures verifier *strength* |

### Instruments added in 0.2.0

Each was added only after passing a pre-registered test (`experiments/vpvnp/`).

| Tool | Question it answers | Evidence |
|---|---|---|
| `estimate_strength` | How strong is the verifier over a mutant population too large to enumerate? Returns an exact interval, not a point. | interval coverage 0.987 at nominal 0.95 |
| `probe_invariance` | Which whole-candidate transformations is the verifier blind to? | found all 11 rotations the physics conservation check accepts; the local gate said AUTO_MERGE |
| `certify_affine` | Can *any* candidate this generator produces pass? (proof of "no") | 0 false certificates in 600; 75 % of impossible cases certified |
| `ablate_relations` | Which relations of a spec actually do work? | localized 3/3 vacuous relations, flagged 3/3 weak samplers |

```python
from gvr import certify_affine
xs = range(5)   # QUICKSTART family x + c with c in [-10, 10] cannot reach x + 12:
print(certify_affine([[1] for _ in xs], list(xs), [x + 12 for x in xs], box=10).status)  # IMPOSSIBLE
```

### Cost-ordered cascades (0.4.0)

`CascadeVerifier` runs checks in order and stops at the first rejection; each `Stage` carries
its cost and its source of truth, and the cascade warns when fewer than two sources are present
(checks sharing a source miss the same errors). `ratio_order` is the classical rule (cost over
rejection probability, optimal for independent checks); `empirical_order` fits the order to
observed catches, which matters because real checks are strongly correlated.
Evidence: `experiments/fused_oracle/` (studies 1 to 4 and `optimize.py`).

```python
from gvr import CascadeVerifier, Stage
oracle = CascadeVerifier([Stage(units, "units", source="dimensions"),
                          Stage(examples, "examples", source="reference"),
                          Stage(data, "data", source="measurement")])
```

### Mechanical limit checks (0.5.0)

`check_limits` takes each parameter to zero (and, optionally, each dimensional parameter to
infinity) and compares the candidate with the known answer of the simpler problem left. Give it a
reference, or a mapping from limit label to the reduced problems' answers you know; limits with no
known answer are reported as unchecked, never passed. `LimitVerifier` makes it a cascade stage.
Study 7 is the reason for the default: on 300 planted dropped terms in problems with hand-chosen
limits, those limits caught 61 %, fewer than the same number drawn at random (75 %), while every
parameter to zero caught 98 %, with no false alarm on 725 correct answers. `experiments/fused_oracle/validate_gvr_limits.py` reproduces that
with this module.

```python
from gvr import Param, check_limits
P = [Param("M1", (0.5, 5)), Param("L1", (0.2, 2)), Param("M2", (0.5, 5)), Param("L2", (0.2, 2))]
known = {"M2->0": rod_alone, "M1->0": arm_with_bent_rod}   # answers you can derive
report = check_limits(candidate, known, P)  # report.failed, report.unchecked
```

## The four domains (the experiment)

As the oracle weakens, the tiers drop out in a fixed order and the loop's job changes:

| Domain | Oracle | Reference | Metamorphic | Consensus | The loop's job |
|---|---|---|---|---|---|
| `code_repair` | complete | ✓ pins | ✓ | ✓ | **find** the answer |
| `physics` | complete (conservation) | ✓ pins | ✓ | ✓ | **find** (exact recovery) |
| `epidemiology` | partial | ✓ but insufficient | ✓ | ✓ but can agree & be wrong | **bound** + flag misspecification |
| `ethics` | none | ✗ gone | ✓ rejects incoherence | ✓ maps dilemmas | **eliminate** incoherence, **locate** conflicts |

Trust always bottoms out on one of three things: a reference, an axiom, or a human.

## Layout

```
gvr/            the installable package
  core.py       Verdict, Verifier tiers, Generator, repair()
  gate.py       mutation-testing coverage gate + survivor triage
  strength.py   sampled verifier strength with exact intervals          (0.2.0)
  invariance.py structured-transform probe: what the verifier can't see (0.2.0)
  impossibility.py  exact "no candidate can pass" certificates          (0.2.0)
  spec_gate.py  relation ablation: which parts of a spec do work        (0.2.0)
  llm.py        LLMGenerator: a language model in the generator slot     (0.3.0)
  cascade.py    cost-ordered check cascades with sources of truth         (0.4.0)
  limits.py     mechanical limit checks: every parameter to zero          (0.5.2)
  domains/      code_repair, physics, epidemiology, ethics  (each exposes run())
  cli.py        gvr-demo entry point
docs/           conceptual + software documentation (see below)
experiments/    all raw research artifacts (machine-code nets, 13-language
                repair, QuixBugs, the difficulty rungs, the more-itertools
                contribution patches, charts, the compiled PDF sources)
  vpvnp/        the 0.2.0 study: PREREG.md, REPORT.md, scripts, raw results
  fused_oracle/ the ten fused-oracle studies: pre-registrations, data, scoring code
tests/          smoke tests, instrument tests, cascade and limits tests, property tests
examples/       run_all.py
```

## A model as the generator (0.3.0)

```python
from gvr import LLMGenerator, repair        # pip install ".[llm]"; reads ANTHROPIC_API_KEY
result = repair(buggy_src, LLMGenerator("bitcount", spec), verifier, budget=3)
```

The model only proposes. `repair` calls the generator's `observe(candidate, verdict)` after
each check, so every retry is steered by the newest counterexample; the model's own claims
are never read. A hosted demo built on this lives in `../gvr-live/` (see its `DEPLOY.md`).

## Documentation

- [docs/INSTALL.md](docs/INSTALL.md) · [docs/QUICKSTART.md](docs/QUICKSTART.md) · [docs/API.md](docs/API.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — the pipeline in depth
- [docs/BENCHMARKS.md](docs/BENCHMARKS.md) — evaluation + honest numbers
- [docs/FINDINGS.md](docs/FINDINGS.md) — durable lessons, incl. the verifier-bugs-caught table
  and §9, what VP ≠ VNP does and does not say about this architecture
- [experiments/vpvnp/REPORT.md](experiments/vpvnp/REPORT.md) — the pre-registered 0.2.0 study
- [docs/CONTRIBUTION.md](docs/CONTRIBUTION.md) — the real more-itertools patch (#616)
- [docs/FILE-INDEX.md](docs/FILE-INDEX.md) — every experiment file annotated
- [docs/CHANGELOG.md](docs/CHANGELOG.md) — the session narrative

## The honesty rule

This project never claims a result the oracle didn't produce. The fuzzing of a mature
library returned *no bugs*, reported as-is. A benchmark that said 5/5 was corrected to
the true 3/5 when verified properly. An un-assertable speedup was left a measurement,
not a guarantee. The discipline caught its own author's verifier mistakes thirty-eight times
(FINDINGS §1): three in the 0.2.0 study, three while building the live demo, one in a patch re-checked before submission, and nine in the fused-oracle studies, plus fourteen more found by two independent audits of studies 7 to 9, `gvr.limits` and its tests. When a pre-registered claim failed
(signed relations vs tallies) it was reported as refuted and replaced, not quietly
dropped. See [docs/FINDINGS.md](docs/FINDINGS.md).

Copyright © 2026 Brett Goodwin. All rights reserved: no use, copying or redistribution
without written permission. See [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
