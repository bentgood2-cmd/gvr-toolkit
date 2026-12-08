# API Reference

Everything public is importable from the top-level `gvr` package.

```python
from gvr import (Verdict, Verifier, ReferenceVerifier, MetamorphicVerifier,
                 ConsensusVerifier, Generator, RepairResult, repair,
                 GateResult, gate, triage, run_domain, run_all)
```

---

## `gvr.core`

### `Verdict(ok, detail="", counterexample=None)`
Dataclass returned by every verifier.
- `ok: bool` — did the candidate pass.
- `detail: str` — human-readable explanation.
- `counterexample` — a concrete witness of failure; the loop feeds it to the generator.

### `class Verifier`
Abstract base. Subclasses implement `check(candidate) -> Verdict`. Attribute `tier: str`.

### `class ReferenceVerifier(reference, run, sample_inputs, equal=None, n=200)`
Differential oracle — the only tier that can *pin* an answer.
- `reference(inp) -> expected`
- `run(candidate, inp) -> actual`
- `sample_inputs(n) -> iterable[inp]` (smallest-first ⇒ minimal counterexamples)
- `equal(a, b) -> bool` (default `==`)
- `n` — inputs sampled per check.
- `check` returns `ok=True` only if every sampled input matches; a candidate that
  raises is a failed verification (crash = fail).

### `class MetamorphicVerifier(relations)`
Checks relations the answer must satisfy; **necessary, not sufficient**.
- `relations: Sequence[(name, predicate)]`, `predicate(candidate) -> bool`.
- `check` fails on the first violated (or erroring) relation.

### `class ConsensusVerifier(verifiers)`
Polls several verifiers. **Detects disagreement, not truth.**
- Unanimous pass → `ok=True` (robust, not a proof).
- Mixed → `ok=False`, detail flags `DISAGREEMENT` (genuine conflict / misspecification).
- Unanimous fail → `ok=False`.

### `class Generator`
Abstract. `propose(buggy, counterexample) -> Iterable[candidate]`. Attribute `label`.
The generator sets the ceiling: the loop can only reach fixes it can express.

### `repair(buggy, generator, verifier, budget=500) -> RepairResult`
Runs generate → verify → repair. Checks `buggy` first; then pulls candidates from
`generator.propose`, re-checking each and feeding the latest counterexample back, until
one passes or `budget` is hit.

### `RepairResult(fixed, candidate=None, tries=0, detail="", history=[])`
Outcome of `repair`. `history` is a short per-step log.

---

## `gvr.gate`

### `gate(candidate, verifier, mutate) -> GateResult`
Mutation-testing coverage gate. Requires an **accepted** candidate (a red baseline
returns `INCONCLUSIVE`). `mutate(candidate) -> iterable[(label, mutant)]`.
- Each mutant the verifier still accepts is a **survivor** (unpinned behavior).
- `decision`: `AUTO_MERGE` (all killed), `ESCALATE` (survivors), `INCONCLUSIVE`
  (no mutants produced, or red baseline).
- A mutant that cannot be checked at all is not counted as a kill.

### `GateResult(decision, killed, total, survivors)`
`survivors` is a list of `(label, mutant)`.

### `triage(candidate, survivors, distinguish) -> {"equivalent": [...], "gaps": [...]}`
Classifies each survivor. `distinguish(candidate, mutant) -> True` if some probe makes
them differ (a true coverage gap) or `False` if identical over the probe set (an
equivalent mutant). This is testing-strength evidence, **not** a proof — separating
equivalent mutants from real gaps is undecidable in general.

---

## `gvr` package helpers

### `run_domain(name)`
Run one study: `"code_repair"`, `"physics"`, `"epidemiology"`, or `"ethics"`.

### `run_all()`
Run all four in order of decreasing oracle strength.

### CLI
`gvr-demo [all|code_repair|physics|epidemiology|ethics]` (also `python -m gvr.cli ...`).

---

## Added in 0.2.0 (evidence: `experiments/vpvnp/REPORT.md`)

### `estimate_strength(candidate, verifier, population, n=200, seed=0, alpha=0.05) -> StrengthEstimate`
Samples a mutant population (a sequence of `(label, mutant)` or a `draw(rng)` callable)
and returns `killed`, `sampled`, `rate`, an exact Clopper–Pearson `ci`, and `survivors`.
Use when the population is too large for `gate` to enumerate (e.g. higher-order
mutants). `sample_combinations(sites, k, compatible)` builds a uniform k-th-order `draw`.
`clopper_pearson(x, n, alpha)` is exposed for reuse. Measurement aid: not a gate decision.

### `probe_invariance(candidate, verifier, transforms, same=None) -> InvarianceReport`
Applies named whole-candidate transformations (`[(name, fn)]`) and reports `blind_to`
(still accepted), `sees` (rejected), `skipped` (returned the same candidate) and `errored`
(raised; reported with the exception, never hidden). Finds far-away members of the
accepted orbit that local mutation misses; only finds invariances in the library given.

### `certify_affine(basis, offset, target, box=None, integer=True) -> Certificate`
Exact rational test that **no** parameter vector of an affine generator
(`offset + basis @ a` on the verifier's sample inputs) can match the reference.
`status` is `IMPOSSIBLE` (with reason and rank) or `UNDETERMINED` — one-sided, never
"possible". Blind spot: rank-deficient basis with the target in span.

### `ablate_relations(relations, mutants, executes=None) -> AblationReport`
Runs each metamorphic relation alone against a mutant pool: `kills`, `unique`,
`unexercised` (rejects nothing), `errored`, `pool`. `executes(mutant)` removes crashing
mutants first so crashes are not credited to any relation. An unexercised relation means
the relation is vacuous, the sampler never reaches its case, or the mutators never make
the fault it guards — a review flag, not a verdict.

---

## Added in 0.3.0

### `LLMGenerator(name, spec="", complete=None, attempts=3, on_reply=None)`
A `Generator` backed by a language model. `complete(system, messages) -> str` is any
backend; the default (`anthropic_complete(model=None, max_tokens=1200)`) uses the Anthropic
SDK (`pip install ".[llm]"`, model from `GVR_MODEL`, default `claude-sonnet-5-5`). Each reply's
first fenced code block is the candidate (`extract_code`); a reply without one is re-asked.
`on_reply(attempt, text, code)` lets a caller log or stream replies.

### `repair(...)` feedback hook
If the generator defines `observe(candidate, verdict)`, `repair` calls it after every check.
`LLMGenerator` uses it to put the newest counterexample into its next prompt. Generators
without the method behave exactly as before.

---

## Added in 0.4.0 (evidence: `experiments/fused_oracle/`, `optimize.py`)

### `Stage(verifier, name, cost=None, source="")`
One check in a cascade: its verifier, a label, its expected cost (`None` = measure it) and the
source its truth comes from (units, reference, data, ...). Tracks `runs`, `rejects` and `seconds`;
`measured_cost` and `reject_rate` are derived from them.

### `CascadeVerifier(stages, min_sources=2)`
Runs stages in order and stops at the first rejection. A crashing stage rejects and says so. The
verdict warns when fewer than `min_sources` distinct sources are present, because checks sharing a
source miss the same errors. `reorder(catches=None)` re-orders the stages: by the ratio rule on
observed reject rates, or, given `catches` (per wrong candidate, the names of the stages that reject
it), by the empirically cheapest order.

### `ratio_order(costs, reject_rates)`, `empirical_order(costs, catches, exhaustive_max=8)`, `expected_cost(order, costs, catches)`
The classical cost-over-rejection-probability order (optimal only for independent checks), the order
fitted to observed catches (exhaustive up to `exhaustive_max` stages, greedy beyond), and the expected
cost of an order.

---

## Added in 0.5.0, fixed in 0.5.1 and 0.5.2 (evidence: `experiments/fused_oracle/`, studies 7 to 9)

### `Param(name, typical, full=None, dimensionless=False)` and `Limit(param, target)`
A problem parameter with the range the others are drawn from (`typical`) and the widest meaningful
range (`full`, whose top sets the infinite extreme). `Limit.label` is `"M2->0"` or `"L->inf"`.

### `mechanical_limits(params, infinities=False) -> [Limit]`
Every parameter to zero, and with `infinities` every dimensional parameter to infinity. Study 7: hand-
chosen limits caught 61 % of planted dropped terms, every parameter to zero 98 %.

### `check_limits(candidate, expected, params, limits=None, constraint=None, draws=5, tol=1e-3, eps=1e-7, seed=0, confirm_eps=None, shrink=0.5) -> LimitReport`
Takes each limit's parameter to its extreme (`eps` times the bottom of its typical range, or the top of
its full range over `eps`) at `draws` points drawn from the typical ranges, and fails the candidate where
its ratio to the expected value differs from 1 by more than `tol`. `expected` is a reference callable or a
mapping from limit label to the known answer of each reduced problem; a label not being checked raises
`ValueError`. Values keep their own type (mpmath stays mpmath), and complex or non-finite values count as
undefined. `confirm_eps` (off by default; must lie between 0 and `eps`) re-checks a failing point, including one whose
expected value is exactly zero, at a more extreme value and passes it if the deviation there is within `tol`
or has fallen to `shrink` (strictly between 0 and 1) times its first value; an undefined or overflowing value
never passes. Study 9 found it removes most false alarms from slowly converging power laws at the cost of
about 4.5 % of constant-factor errors; with logarithms it removes none and lets 9 % through, so a
logarithm's known answer must include its constant instead.

### `LimitReport(ok, passed, failed, unchecked, skipped, counterexample)`
`ok` is true when no checked limit failed, which includes the case where nothing could be checked, so
read `passed` too. Unchecked (no known answer) and skipped (ruled out by the constraint, or the expected
value undefined) limits never count as passes.

### `LimitVerifier(expected, params, **kwargs)`
`check_limits` as a `Verifier`, for use alone or as a cascade stage. Rejects a candidate when no limit
could be checked.

---

## Design invariants

1. A crash during verification is a **failed verification**, never an exception that
   aborts the loop.
2. The gate never silently auto-accepts: a red baseline or no-mutants case is
   `INCONCLUSIVE`, surfaced for review.
3. `MetamorphicVerifier` and `ConsensusVerifier` can only **reject** or **flag** — they
   never certify truth. Only `ReferenceVerifier` pins an answer, and only where a
   trusted reference exists.
