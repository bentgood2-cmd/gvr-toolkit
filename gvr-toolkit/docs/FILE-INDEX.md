# File Index

Every file in the workspace, grouped by the phase that produced it. Line counts are
approximate. Scripts are self-contained and print their own results unless noted.

## Phase 1 — Machine-code self-learning

A neural network written directly in x86-64 (NASM `-f bin`, hand-written ELF, Linux
syscalls, no libc) that reads/regenerates its own bytes and learns its own instruction
semantics by single-stepping the CPU (SIGTRAP), with sandboxed `fork`+signal
experiments.

| File | What it is |
|------|------------|
| `selfnet.asm` … `selfnet10.asm` | The machine-code self-learning net series (SSE2/x87 backprop, softmax, Adam, minibatching), each iteration adding self-reference / self-modeling. |
| `verify2.py`, `verify3.py`, `verify4.py` | objdump/capstone harnesses that check the assembled bytes against intended semantics. |
| `x86sem.py` | x86 instruction-semantics reference used to validate what the net learned. |
| `emu_diff.py` | Differential test: run every instruction the net observed through the Unicorn CPU emulator and diff against the real CPU. |
| `anomaly_report.py` | Triage: where the real CPU disagrees with the capstone disassembler (the "capstone gaps"). |
| `calib.py` | Confidence calibration / "knows vs is" self-knowledge (bisection on an exponent, ECE). |

## Phase 2 — Code generation, transfer, active learning

| File | What it is |
|------|------------|
| `codegen.py` | Toy discrete-diffusion (mask-predict) code generator + verifier-guided decoding + interpreter oracle. |
| `multidomain.py` | Multi-domain transfer study (how much a learned signal carries across domains). |
| `proto.py`, `proto2.py`, `proto_train.py`, `proto_conv.py` | Active-learning / convergence prototypes. The recurring law: selection beats random only when the informative signal is rare and there is enough learnable data. |
| `proto_active.py` | Active-learning study (gradient-alignment / surprise fitness). |
| `proto_opt.py`, `ref.py` | Small optimization / reference prototypes. |
| `engine.py` | The universal `Engine` abstraction with `ArithDomain` and `PatchDomain` adapters — first form of the generate→verify→repair loop over a `(generator, oracle)` interface. |

## Phase 3 — Universal repair, polyglot, overfitting

| File | What it is |
|------|------------|
| `polyglot.py`, `polyglot2.py`, `polyglot3.py` | Cross-language repair across 3 → 10 → 13 languages with real toolchains; leave-one-language-out verifier transfer. |
| `stress.py` | Two-edit-bug stress test (bugs needing more than one change). |
| `overfit.py`, `overfit2.py`, `overfit3.py` | Overfitting defense: ≥2–3 anchor tests, a consensus "strange loop" (patches vote, credibility re-weights the vote), and a measured precision/coverage frontier. |
| `overfit_policy.py` | The abstain-and-escalate policy (gate 0.5 → ~97% auto-fixed at ~98% precision). |
| `quixbugs.py` | QuixBugs harness: `load`, `passes`, `sites`, `mutants`; AST mutation generator (~22%). |
| `me_as_model.py` | Claude-authored fixes for the QuixBugs programs (100% after a 1-iteration repair). |
| `sbfl.py` | Spectrum-based fault localization (Ochiai). Reported as a mixed/negative result. |
| `repair_agent.py` | Automated agent with a pluggable generator slot: `MutationGenerator` (live) and `LLMGenerator` (OpenAI-compatible, dry-run). |
| `code_patcher.py` | Applies/represents patches for the agent suite. |
| `client_assistant.py` | Client-facing code-explaining assistant wired to the repo + the agent's diffs; routes explain/factual/escalate; draft-and-approve or disclosed-assistant mode; pluggable LLM slot. Never impersonates the human. |

## Phase 4 — Hard benchmarks + the unified agent

| File | What it is |
|------|------------|
| `hard.py` / `hard_fix.py` | **Rung 1**: 8 subtle algorithmic bugs + differential/property oracle; the fixes. |
| `hard2.py` / `hard2_fix.py` | **Rung 2**: correct-output bugs (quadratic, race) + scaling/stress oracle; the fixes. |
| `rung3.py` / `rung3_fix.py` | **Rung 3**: metamorphic oracles (no reference) + verify-the-verifier; the fixes. |
| `agent.py` | The unified repair agent: tiered verifier (`v_reference`/`v_scaling`/`v_metamorphic`), pluggable generators (`ClaudeModel`, `Mutation`), the repair loop, and the consensus guard. |

## Phase 5 — Optimization + deterministic oracles

| File | What it is |
|------|------------|
| `optimize_exactly_n.py` | `exactly_n` optimization proven by a timed A/B with correctness held fixed; shows a correctness oracle is blind to speed. |
| `opcount.py` | Deterministic, assertable efficiency oracles: bounded-consumption (catches the `sum()` rewrite) and an allocation-scaling probe that *refuted* the "O(n) peak" hypothesis. |

## Phase 6 — Real-bug benchmark (`more-itertools`)

| File | What it is |
|------|------------|
| `bench_oss.py` | BugsInPy-style harness v1: buggy parent + overlaid regression test; added-test detection. |
| `bench_oss2.py` | v2 detection (touched classes before/after overlay) → 12/26 reproduced. |
| `bench_fix.py` | Apply + verify the first batch of blind fixes; compare to upstream. |
| `reverify.py`, `reverify2.py` | Re-verify fixes against **full** test classes (this is what corrected 5/5 → the true 3/5 → corrected 5/5). |
| `surface.py` | Surface buggy functions + failing tests for new reproduced bugs. |
| `fixnew.py` | The 3 additional blind fixes (`sliced`, `interleave_evenly`, `one`/`only`), full-class verified. |

## Phase 7 — Coverage gate + triage

| File | What it is |
|------|------------|
| `coverage_gate.py` | Mutation-testing gate: rejects red baselines, scores surviving behaviors, honest about equivalent mutants. |
| `agent_gate.py` | The gate wired into the agent as a post-fix stage, generalized to run against any tier oracle; shows mutation score = verifier strength. |
| `triage.py` | Separates equivalent mutants from true coverage gaps by differential testing fix vs mutant. |
| `probes.py` | Hardened per-domain probe distributions (distinct/dup/negative/wide/edge) used by triage. |

## Phase 8 — Open-bug hunt + the contribution

| File | What it is |
|------|------------|
| `fuzz.py`, `fuzz2.py`, `fuzz3.py` | Contract/differential/metamorphic fuzzers of `more-itertools` HEAD (null result, honestly reported). |
| `msp.py` | The direct multiset-partition generator + exhaustive verification (196/196) + benchmark. |
| `verify_616.py` | Verification of the opt-in `distinct=` enhancement (regression + completeness). |
| `exactly_n.patch` | Patch: the `exactly_n` negative-`n` fix + C-offload optimization + deterministic consumption test (already merged upstream; kept as a worked example). |
| `set_partitions_distinct.patch` | **The deliverable**: opt-in `distinct=` for `set_partitions` backed by the direct generator. Mergeable against #616. |

## Misc / scaffolding

| File | What it is |
|------|------------|
| `rigor.py`, `rigor2.py` | Rigor sweeps (rigor.py exceeded the background time limit and was replaced by the leaner rigor2.py). |
| `repair_test.py` | Test scaffolding for the repair agent. |

## The `oss/repo` clone

A local clone of `more-itertools` is checked out under `oss/repo`. The library work
runs against it with `PYTHONPATH=/home/claude/oss/repo`. The patches apply to this
clone; `git diff` there regenerates them.

## Phase 10 — VP ≠ VNP study (`experiments/vpvnp/`)

| File | What it is |
|------|------------|
| `PREREG.md` | Hypotheses, metrics and add/don't-add rules, written before any run. |
| `REPORT.md` | Results against the registration, including the refuted claim and the wrong prediction. |
| `corpus.py` | 12-function corpus with trusted references + AST mutation engine (first/higher order). |
| `c1c2_strength.py`, `c1_triage.py` | C1/C2: exact higher-order mutant enumeration, first-order predictor, CI calibration; survivor triage. |
| `c3_signed.py` | C3: signed vs tally verifiers (exact accepted sets), probe vs local gate, physics conservation probe. |
| `c4_impossible.py` | C4: impossibility certificates vs brute force and `repair` exhaustion (600 instances). |
| `c5_specgate.py`, `c5_specgate_defs.py` | C5: planted spec defects; candidate gate vs relation ablation. |
| `validate_modules.py` | Re-derives C2–C5 outcomes through the shipped modules; asserts they match. |
| `symmetry_sat.py` | Companion study: SAT formula automorphism groups (nauty), lex-leader payoff, semantic vs syntactic symmetry (needs `pynauty`, `python-sat`). |
| `results/*.json` | Raw outputs behind every number in `REPORT.md`. |

## Phase 11 — Live demo (`../gvr-live/`, outside the package)

| File | What it is |
|------|------------|
| `server.py` | FastAPI app: live / recorded / offline modes, rate limit and daily cap, SSE stream of each step. |
| `sandbox.py` | One resource-limited child process per candidate or mutant; empty environment. |
| `programs.py` | The six bundled QuixBugs programs, input generators, AST mutation engine. |
| `static/index.html` | The live page. |
| `recorded_runs.json` | The 8 Dec 2026 recording (Claude as generator), served when live runs are unavailable. |
| `Dockerfile`, `DEPLOY.md` | Container build and hosting guide. |
| `tests/test_live.py` | End-to-end, sandbox isolation, no-secrets, recorded-mode and rate-limit tests. |

## Phase 12 — Fused oracles (`experiments/fused_oracle/`, `gvr/cascade.py`, `gvr/limits.py`)

| File | What it is |
|------|------------|
| `gvr/cascade.py` | Cost-ordered check cascades (0.4.0): each stage's source of truth, a warning when fewer than two sources are present, ratio and empirical ordering. |
| `gvr/limits.py` | Mechanical limit checks (0.5.0, fixed in 0.5.1 and 0.5.2): every parameter to zero, known answers from a reference or from the reduced problems, optional second-extreme confirmation. |
| `tests/test_limits.py`, `tests/test_limits_properties.py` | Unit and regression tests, and ten Hypothesis properties of `check_limits`. |
| `experiments/fused_oracle/README.md` | The ten studies at a glance, what they mean for an oracle, corrections, how to reproduce, and a file guide. |
| `experiments/fused_oracle/PREREG*.md`, `PREDICTIONS.md` | The pre-registrations, each written before its data, with amendments, deviations and post-audit corrections logged in place. |
| `experiments/fused_oracle/study*.py`, `mutation_study.py`, `fused_oracle.py` | The prototype and the scoring code of every study; `study3.py` is the harness shared by studies 3, 4 and 6. |
| `experiments/fused_oracle/problems*.py`, `verify*.py` | Problem sets and independent re-derivations of every reference. |
| `experiments/fused_oracle/answers*/`, `runs5*/`, `checkers8/`, `prompts8/`, `agent_prompt*.txt` | The exact prompts and the model outputs, verbatim. |
| `experiments/fused_oracle/optimize.py`, `followups.py`, `correlation.py`, `posthoc*.py`, `sensitivity78.py` | Post-hoc analyses, labelled as such. |
| `experiments/fused_oracle/validate_gvr_limits.py` | Reproduces study 7 through the released `gvr.limits`. |
| `../papers/fused-oracle-paper.md`, `.pdf`, `fused-oracle-figs/` | The paper (outside the package). |
