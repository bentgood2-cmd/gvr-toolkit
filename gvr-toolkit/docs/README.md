# Generate → Verify → Repair

A research codebase built from scratch, tracing one idea from raw machine code to a
real open-source contribution: **a program can reliably improve code when, and only
when, it can check the result against a real oracle — and the oracle, not the
generator, is the hard part.**

This directory documents everything in the workspace. Start here, then follow the
links.

- [ARCHITECTURE.md](ARCHITECTURE.md) — the repair system: pluggable generator, tiered
  verifier, mutation gate, survivor triage.
- [BENCHMARKS.md](BENCHMARKS.md) — how the system is evaluated and the honest numbers.
- [CONTRIBUTION.md](CONTRIBUTION.md) — the `more-itertools` `set_partitions(distinct=)`
  work (issue #616): bug analysis, the direct multiset-partition algorithm, proof.
- [FINDINGS.md](FINDINGS.md) — what was actually learned, including every mistake the
  verifiers caught and the limits the method bottoms out on.
- [FILE-INDEX.md](FILE-INDEX.md) — an annotated index of every file.
- [API.md](API.md), [QUICKSTART.md](QUICKSTART.md), [INSTALL.md](INSTALL.md) — using the package.
- [../experiments/vpvnp/REPORT.md](../experiments/vpvnp/REPORT.md) — the 0.2.0 study: six
  consequences of VP ≠ VNP tested against pre-registered rules (FINDINGS §9).

## The through-line

The work began with a neural network written directly in x86-64 machine code that
reads and regenerates its own bytes, and that learns what its own instructions do by
watching the CPU single-step. From there the question generalized: if a system can
*propose* a change, what does it take to *trust* the change? The answer, re-discovered
at every level, is a loop:

```
        ┌─────────────┐     candidate      ┌──────────────┐
        │  GENERATOR  │ ─────────────────► │   VERIFIER   │
        │ (pluggable) │ ◄───────────────── │ (the oracle) │
        └─────────────┘   counterexample   └──────────────┘
              ▲                                    │ pass
              │ repair                             ▼
              └──────────────────────────  accept / gate / escalate
```

The generator sets the *ceiling* (it decides which fixes are even reachable); the
verifier sets the *floor of trust* (a weak verifier doesn't just miss bugs, it
manufactures false success). Almost every real finding in this codebase came from a
verifier being wrong — usually one of ours — and being caught.

## What is here, in one paragraph

A machine-code self-modeling net and the differential harnesses that check it; a
discrete-diffusion code generator with an interpreter oracle; cross-language program
repair across 13 languages; an overfitting defense (anchor tests + consensus +
abstain/escalate); a three-rung benchmark of progressively harder bugs (subtle
algorithmic → correct-output performance/concurrency → metamorphic with no reference);
a unified repair **agent** with a tiered verifier and a pluggable LLM-generator slot;
a mutation-testing **coverage gate** and **survivor triage**; a BugsInPy-style
real-bug benchmark on `more-itertools`; and a real, mergeable contribution to that
library with a direct multiset-partition algorithm that is ~15,000× faster on
duplicate-heavy input. Version 0.2.0 adds four verifier instruments, each admitted only
after a pre-registered test: sampled strength with exact intervals, an invariance probe,
impossibility certificates for affine generators, and spec relation ablation.

## Running things

Everything is standard Python 3 (plus NASM/Unicorn for the assembly phase, and
`pytest` for the library work). Scripts are self-contained and print their own
results; most finish in seconds. The `more-itertools` work runs against a local clone
under `oss/repo` with `PYTHONPATH` pointed at it. See each file's header and
[FILE-INDEX.md](FILE-INDEX.md).

## The honesty rule

This codebase holds itself to one standard above cleverness: **never claim a result
the oracle didn't actually produce.** The fuzzing of a mature library returned *no
bugs*, and that null result is reported as-is rather than dressed up. A "fix" that
passed one test but failed the full suite was downgraded from 5/5 to the true 3/5. An
optimization's speedup that couldn't be made into a deterministic assertion was left
as a measurement, not a guarantee. See [FINDINGS.md](FINDINGS.md).
