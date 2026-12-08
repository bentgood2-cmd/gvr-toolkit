# Architecture

The repair system is four pluggable pieces. Each was built and validated in
isolation, then integrated in `agent.py` and `agent_gate.py`.

```
   ┌────────────────────────────────────────────────────────────────────┐
   │                          REPAIR PIPELINE                           │
   │                                                                    │
   │   buggy ──► VERIFIER ──fail+counterexample──► GENERATOR            │
   │               │                                   │  candidate     │
   │               │ ◄─────────────────────────────────┘                │
   │               ▼ pass                                               │
   │             GATE (mutation score)                                  │
   │               │                                                    │
   │      ┌────────┼─────────┐                                          │
   │      ▼        ▼         ▼                                          │
   │  AUTO-MERGE  ESCALATE  INCONCLUSIVE ──► TRIAGE (equiv vs real gap) │
   │                                                                    │
   │  0.2.0 instruments (opt-in, beside the loop):                      │
   │   budget exhausted? ─► IMPOSSIBILITY certificate (no fix exists)   │
   │   population too big? ─► STRENGTH estimate with exact interval     │
   │   far-away blind spots? ─► INVARIANCE probe (structured transforms)│
   │   which checks do work? ─► SPEC ablation (relation by relation)    │
   └────────────────────────────────────────────────────────────────────┘
```

## 1. Generator (pluggable slot)

The generator proposes a candidate fix given the buggy source and the verifier's
counterexample. It is a swappable interface so the same loop can run with:

- **Claude-as-model** (`agent.py` `ClaudeModel`): one grounded candidate from reasoning
  about the bug + the failing case. This is what fixed the real bugs.
- **Blind mutation** (`agent.py` `Mutation`, `repair_agent.py` `MutationGenerator`):
  AST operator/constant mutations tried against the oracle until one passes. ~22% on
  QuixBugs.
- **LLM backend** (`repair_agent.py` `LLMGenerator`, `client_assistant.py`): an
  OpenAI-compatible slot (`LLM_API_BASE`/`LLM_API_KEY`/`LLM_MODEL`), used in dry-run
  here since the sandbox has no model API.

**The generator sets the ceiling.** `agent_gate.py` demonstrates this directly: on the
same verifier, blind mutation fixes `merge` (an operator flip it can express) but
*cannot* fix `dijkstra` (whose fix deletes a statement), while Claude one-shots both. A
perfect oracle cannot rescue a generator that can't reach the fix.

## 2. Verifier (tiered oracle)

Verification is first-class and tiered by strength. The agent uses the strongest
oracle a given bug admits:

| Tier | What it checks | Where | Example |
|------|----------------|-------|---------|
| **Reference / differential** | output == an independent correct implementation, over randomized inputs | `hard.py` | Dijkstra vs Bellman-Ford |
| **Property / invariant** | a structural law holds | `hard.py` | topo order valid; partition conserves items |
| **Scaling** | complexity, not value (log-log slope) | `hard2.py` | quadratic `dedupe` |
| **Stress / concurrency** | an invariant under adversarial scheduling | `hard2.py` | lost-update race |
| **Metamorphic** | relations the answer must satisfy, *no reference needed* | `rung3.py` | `decode(encode(x))==x`; `var(x)==var(x+1e8)` |
| **Consensus** | the oracle itself, by agreement among independent oracles on known-correct code | `rung3.py` | flags the oracle that rejects correct code |

Counterexamples are returned smallest-first (inputs generated in increasing size), so
the generator receives a minimal failing case.

## 3. Gate (mutation-testing coverage check)

After a fix passes correctness, `coverage_gate.py` / `agent_gate.py` ask a different
question: *does the oracle actually pin this behavior down?* It mutates the fixed
function (one comparison/operator at a time, via tokenizer so spacing is irrelevant)
and re-runs the oracle:

- a mutant the oracle **kills** → behavior is pinned;
- a mutant that **survives** (oracle still passes) → behavior the oracle doesn't
  constrain;
- a **red baseline** (the fix fails its own tests) → rejected before any mutation.

The mutation score is a *quantitative measure of verifier strength*. The same `merge`
fix scores 5/5 under a strong differential oracle (AUTO-MERGE) and 3/5 under a weak
two-case oracle (ESCALATE). The gate never silently auto-merges; `INCONCLUSIVE` is
returned when it cannot generate mutants, rather than a vacuous pass.

## 4. Triage (equivalent mutant vs real gap)

A surviving mutant is not automatically a coverage gap — it may be an *equivalent
mutant* (behaviorally identical, hence unkillable). `triage.py` differential-tests the
fix against each survivor over a hardened input distribution (`probes.py`: distinct
values, duplicates, negatives, wide ranges, structural edges):

- identical output on every probe → **equivalent** (harmless; the oracle was right);
- a differing input → **true gap** (the oracle under-tests; a human should look).

This turns "ESCALATE: trust me, probably fine" into "N proven-equivalent, M real gaps."
Its honest limit: "equivalent" means *no difference found under the probe
distribution*, not a proof — distinguishing equivalent mutants from real gaps is
undecidable in general, so triage is a review aid, not a verdict.

## 5. Instruments added in 0.2.0 (`gvr/strength.py`, `invariance.py`, `impossibility.py`, `spec_gate.py`)

None of these changes what the loop decides; each answers a question the loop could not.
All four were admitted only after a pre-registered test (`experiments/vpvnp/PREREG.md`,
results in `REPORT.md`), and each module was re-validated by re-deriving the experiment
outcomes through the shipped code.

- **Strength estimate.** `gate` enumerates; when the mutant population is too large
  (higher-order mutants grow as C(m, k)) `estimate_strength` samples it and returns an
  exact Clopper–Pearson interval. "Killed all 50 sampled" reads as "strength ≥ 0.93", not
  100 %. A measurement aid only: higher-order survivors were mostly equivalent rewrites.
- **Invariance probe.** A verifier pins an answer only up to its invariance group, and
  aggregation (sums, votes) adds invariances. Local mutation explores a neighbourhood;
  `probe_invariance` applies whole-candidate transformations (sign flip, rotation,
  reflection…) and reports which ones the verifier cannot see. It finds only what is in its
  transform library.
- **Impossibility certificate.** When the generator is affine in its parameters and the
  verifier is exact equality on finitely many inputs, `certify_affine` proves by exact
  rational rank that no parameter vector can pass — turning "budget exhausted" into
  "no fix exists in this family". One-sided: it never claims a fix *does* exist.
  Blind spot: rank-deficient basis with the target in span.
- **Spec ablation.** `ablate_relations` runs each metamorphic relation alone against a
  mutant pool. A relation that rejects nothing is vacuous, unreached by the sampler, or
  guarding a fault the mutators never make. Complements the candidate gate (stronger on
  vacuous relations and weak samplers, weaker on weakened properties); neither catches a
  spec that precisely encodes the wrong intent.

## Where it bottoms out

Trust is not infinite-regress. Every tier grounds on exactly one of three things: a
**trusted reference**, a **mathematical axiom** (a metric law, shift-invariance), or a
**human**. The consensus tier catches a broken oracle only by testing it against code
*already known* correct — moving the trust, not eliminating it. This is stated plainly
rather than hidden; see [FINDINGS.md](FINDINGS.md).
