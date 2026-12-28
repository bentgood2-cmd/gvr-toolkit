# Session Narrative

The arc of the work, in the order it happened. Each phase set up the next; the
through-line is in [README.md](README.md).

## Phase 1 — Can a program understand itself?
Started with a neural network written directly in x86-64 machine code that reads and
regenerates its own bytes, then learns what its own instructions *do* by single-stepping
the CPU and watching the effects. Added evolutionary and "fractal" self-adaptation,
learning-progress fitness, and calibrated self-knowledge. Built differential harnesses
(objdump/capstone/Unicorn) to check it — the first appearance of "the verifier is the
hard part" (a register-parsing bug in the harness inflated false findings until it was
cross-checked against capstone's own API).

## Phase 2 — From self-modeling to code
Generalized to code: a discrete-diffusion generator that writes a whole program at once
and checks it against an interpreter oracle; transfer and active-learning studies that
produced the recurring law — *selection beats random only when the informative signal is
rare and there is enough learnable data.* Crystallized the universal `(generator, oracle)`
`Engine`.

## Phase 3 — Universal repair
Pushed the loop across languages (3 → 10 → 13, real toolchains) and into an automated
repair agent with a pluggable generator slot. Confronted overfitting head-on: anchor
tests, a consensus strange-loop, and abstain/escalate, with a measured precision/coverage
frontier. On QuixBugs, blind mutation managed ~22%; Claude-as-model reached 100%; learned
ranking (SBFL) did **not** reliably transfer — reported as a negative.

## Phase 4 — Harder bugs, honest oracles
Built three rungs of increasing difficulty: subtle algorithmic bugs (differential
oracle), correct-output performance/concurrency bugs (scaling/stress oracle), and
metamorphic bugs with no reference at all (plus verify-the-verifier). The oracle had to
be debugged twice in rung 2. Unified everything into one agent with a tiered verifier.

## Phase 5 — What "optimize" really needs
Optimized `exactly_n` and discovered that a correctness oracle is blind to a
constant-factor win; a timed A/B revealed and guided it; a deterministic oracle then
*refuted* my explanation of the win. Settled on bounded-consumption as the assertable
contract and left the raw speedup as an honest measurement.

## Phase 6 — Real bugs
Built a BugsInPy-style benchmark on `more-itertools`: reproduce the buggy parent of a
historical fix, use the maintainer's own test as the oracle, fix blind. Improved detection
(4/11 → 12/26 reproduced). The headline correction of the whole session happened here: a
reported 5/5 was really 3/5, because the harness under-verified (one test node, not the
full class). Corrected to 8/8 once the oracle was complete.

## Phase 7 — Coverage, and the verifier's own blind spots
Added a mutation-testing coverage gate (mutation score = verifier strength) and survivor
triage (equivalent mutant vs real gap). The gate caught two of my own tooling bugs before
catching anything in the code.

## Phase 8 — Open bugs and a real contribution
Fuzzed HEAD for *open* bugs and honestly found none (~18,000 seeds, every candidate traced
to a test error or intended behavior). Turned the one genuinely-actionable open issue
(#616) into a mergeable patch: an opt-in `distinct=` for `set_partitions`, backed by a
direct multiset-partition generator that crosses the Bell(n) ceiling (~15,000× faster on
duplicate-heavy input), proven on 196/196 configurations.

## Phase 9 — Documentation
Documented the whole codebase (this `docs/` set), added module docstrings to every file,
and rendered a browsable version.

## Phase 10 — VP ≠ VNP, tested against the architecture (0.2.0)
Turned six proposed consequences of the VP ≠ VNP results into pre-registered tests. One
claim (signed relations vs tallies) was refuted and replaced by the invariance rule; one
of my own predictions (that a spec gate would add nothing) was wrong. Added four modules
whose tests passed — `strength`, `invariance`, `impossibility`, `spec_gate` — each
re-validated by re-deriving the experiment outcomes through the shipped code. See
`experiments/vpvnp/REPORT.md` and FINDINGS §9. Brought every document up to date
(README, ARCHITECTURE, QUICKSTART, INSTALL, BENCHMARKS, FINDINGS §1, the report and the
oracle-gradient paper), and made the PDF build scripts path-independent.

## Phase 11 — A model in the loop, live (0.3.0)
Recorded six real QuixBugs repairs with Claude as the generator (one first attempt each,
written before any run): every fix passed both oracles, and the gate escalated four of six
because the tests left behaviour unpinned. The recording harness had two bugs of its own
(a substring match patched the wrong line; triage judged equivalence on one distribution),
both caught and fixed before the recording. Added `LLMGenerator` and an `observe` feedback
hook to `repair`, then built `gvr-live/`: a hosted demo that streams live model repairs
through sandboxed verification, gating and triage. Its first sandbox batched mutants in one
process, so one runaway mutant marked a whole batch as killed; it now isolates every source.

## Phase 12 — Fused oracles (0.4.0 to 0.5.1)
Asked when stacking checks from different sources of truth actually helps, and answered it in ten
pre-registered studies (`experiments/fused_oracle/`, paper in `papers/`). Random errors need one
independent check; structured errors defeat every check that shares their assumption (cheap checks 11 %,
one independent source 96 %). Real model errors were rare and mostly global. One that slipped through, a
dropped term, led to the finding that limits chosen by hand remove the part a problem adds (61 % against
98 % for every parameter to zero), which held without a reference when a model supplied the reduced
answers. Shipped `gvr.cascade` (0.4.0) and `gvr.limits` (0.5.0). An independent audit agent then found nine
errors the author's own checks had missed, four of them in `gvr.limits`: all fixed in 0.5.1 with regression
tests, corrected numbers reported in place, no verdict changed. Added Hypothesis property tests (each of six
planted bugs fails them) and a sensitivity analysis that showed one claim, Study 8's false-alarm rate, holds
only at the pre-registered setting.
A second audit, of Study 9, the sensitivity runs and the tests, found three more bugs in the
confirmation option (fixed in 0.5.2), Study 9's missing pre-registered intervals, and that the tests could
not see six kinds of bug; the suite now fails on each of 14 planted bugs. No published number changed.

## Packaging fix (28 December 2026)
The new continuous-integration run, the first in a clean environment, found that one regression test
(`test_limits.py`, from the 0.5.1 audit) imports `mpmath`, which the `dev` extra did not declare; the suite had
only passed where `mpmath` was already installed. The `dev` extra now includes it. In a fresh virtual
environment the suite went from 49 of 50 to 50 of 50. No library code changed.
