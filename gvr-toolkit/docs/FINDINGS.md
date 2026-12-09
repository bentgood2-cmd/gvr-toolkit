# Findings

The durable results, stated honestly — including the ones that corrected me.

## 1. The verifier is the hard part

The generator decides which fixes are *reachable*; the verifier decides which claims
are *true*. A weak verifier is worse than no verifier, because it manufactures false
confidence. Nearly every real finding in this codebase was a verifier being wrong and
getting caught:

| Where | The verifier bug | Consequence if trusted |
|-------|------------------|------------------------|
| Rung 2 scaling | path graph never filled the BFS queue | a real O(V²) bug would pass |
| Rung 2 race | local read-modify-write is GIL-safe; never raced | a real race would pass |
| Rung 2 perf | `pop(0)`'s O(n) is a C `memmove` — too cheap to show | mis-picked a non-bug as the target |
| Real-bug bench | ran one test node, not the full class | reported 5/5 when the truth was 3/5 |
| Coverage gate v1 | "killed" counted collection errors against a red baseline | 42/42 fake kills |
| Coverage gate mutator | only matched space-padded operators | vacuous 0/0 "pass" |
| `#616` verification | `sorted()` on `frozenset`s (subset is a partial order) | equal partition sets compared unequal |
| Triage | duplicate-heavy probe distribution | would miss a real gap on distinct inputs |
| 0.2.0 spec ablation (draft) | crashes credited to whichever relation ran the candidate | a tautology looked like it did work |
| 0.2.0 certificate test design | every rank-deficient test case happened to be solvable | completeness reported as 100 %; truth 75 % |
| 0.2.0 invariance probe | transforms that raised were silently "skipped" | validation saw zero blind spots where there were eleven |
| Replay recording harness | patched the AI's fix onto the first substring match (`return []` inside the `n == 1` branch) | a correct AI fix recorded as failing |
| Replay triage | judged equivalence on one input distribution only | real gaps labelled harmless |
| Live sandbox v1 | ran a batch of mutants in one child; one runaway mutant crashed it | the whole batch counted as killed |
| `#616` patch, months later | the unhashable fallback still hashed its elements; no test ever ran it | "complete and mergeable" while crashing on its own fallback path |
| Fused-oracle study 2, units check | a crash on an unhandled function (Abs) was counted as a catch | units credited with four errors it never detected |
| Fused-oracle study 1, comparison | tolerance became absolute for values below 1 | 0.5 % meant "anything under 0.005" for accelerations near 1e-6 |
| Fused-oracle study 3, units check | a pre-collection fix (combining logarithms) also folded coefficients into exponents | 20 correct answers rejected, e.g. `u*log(m0/mf)` read as `log((m0/mf)**u)` |
| Fused-oracle study 3, reference check | sympy returned the negative root of two force balances; the comparison flagged them | two correct references reported as failing |
| Fused-oracle study 4, reference check | the simulated landing event fired at launch | a correct slope range "verified" against a distance of zero |
| Fused-oracle study 5, relation check | a relation sampler drew points outside the stated domain | correct code "failed" an identity where it was never required to hold |
| Fused-oracle study 5, references | high-precision references computed in worker threads shared one global precision setting | a correct function failed intermittently against a reference computed at the wrong precision |
| Fused-oracle study 5, achievability proof | the sampled ground truth never comes within 1e-7 of the zero of log(sinh x) at asinh(1) | the "careful" implementation that proved the spec achievable fails the stated spec there; a model run found it |
| Fused-oracle study 8, answer grading | a checker's reduced answer was graded on different random points from those used to flag candidates | a slowly converging limit graded "correct" while every correct answer it checked was flagged |
| Fused-oracle study 7, units check (audit) | a planted error that collapsed to the constant 0 was compared as dimensionless | units credited with 7 catches (2 %); it made none |
| Fused-oracle study 7, stated limits (audit) | a hand-chosen limit on a strict constraint boundary failed the constraint at every draw | two stated limits never evaluated; hand-chosen limits under-credited |
| Fused-oracle study 7, error generator (audit) | dropping a term from a sum also dropped it from every identical copy of that sum | 16 planted errors were not the pre-registered one-term omission |
| Fused-oracle study 8, post-hoc rule (audit) | an answer undefined at the first extreme passed the convergence rule (inf <= inf) | the rule's cost reported as 13 catches; it was 0 |
| gvr.limits 0.5.0 (audit) | expected values converted to float underflowed to 0 and took the "exactly zero" branch | a wrong mpmath answer passed when both values underflowed |
| gvr.limits 0.5.0 (audit) | numpy complex results were cast to real with only a warning | a complex answer passed |
| gvr.limits 0.5.0 (audit) | the verifier passed when no limit was checked, and unknown limit labels were ignored | a mistyped label made any answer pass |
| gvr.limits 0.5.0 (audit) | confirm_eps was not required to be more extreme than eps | a less extreme "confirmation" passed a wrong answer |
| Fused-oracle harness, evaluation (audit) | the imaginary-part threshold is absolute, so values with imaginary parts under 1e-12 count as real | none observed (results identical with a relative threshold); left as is so studies 3 to 6 reproduce |
| gvr.limits 0.5.1, confirm_eps (second audit) | a ratio that overflowed to inf made the shrink test inf <= inf | a wrong answer passed under confirmation (the fix made in posthoc8 never reached the library) |
| gvr.limits 0.5.1, confirm_eps (second audit) | shrink was not validated | with shrink >= 1 a deviation that did not shrink at all passed |
| gvr.limits 0.5.1, confirm_eps (second audit) | points whose expected value is exactly 0 were never re-checked | the library's rule differed from the published post-hoc rule |
| Fused-oracle study 9, analysis (second audit) | pre-registered intervals for H1, H5 and H6 were not computed | H3's and H6's intervals both include their thresholds, which the write-up did not say |
| gvr.limits tests (second audit) | the suite could not see a limit never taken, a 10x looser tolerance, a wrong infinite extreme, an untested zero branch, an ignored seed, or half the confirm rule | such bugs would have shipped; 14 planted bugs now each fail the suite |
| Fused-oracle study 10, protocol | the answer key sat readable in the folder the models' prompt was read from | eight perfect, identical answer sets could not be told apart from key access; study 10b kept the key off disk and found the same near-perfect accuracy |

The discipline that held: **when a result looked too clean or too alarming, the next
move was to doubt the verifier, not celebrate or panic.** That reflex found most of the
above. The fourteen rows marked "audit" were not found by it: independent agents, given the code
and the pre-registrations but none of the reasoning, found them after the studies were
written up (nine in a first audit, five in a second that covered study 9 and the tests). Self-review is not enough; an outside audit belongs in the method.

## 2. Trust bottoms out — there is no free oracle

Every verification tier grounds on one of exactly three things:

1. a **trusted reference** implementation (differential testing),
2. a **mathematical axiom** the answer must obey (metric laws, shift-invariance,
   round-trip identity), or
3. a **human**.

"Verify the verifier" (rung 3) catches a broken oracle only by testing it against code
*already known* correct — it moves the trust, it does not remove it. Metamorphic
oracles are **necessary but not sufficient**: `variance` passing shift-invariance does
not prove it correct, only shift-invariant. This is a real ceiling, acknowledged rather
than papered over.

## 3. Some wins are irreducibly empirical

The `exactly_n` optimization is ~6× faster, but that speedup could **not** be turned
into a deterministic, machine-independent assertion: it is allocation churn and
cycles, which peak-memory and item-count oracles both miss. So it is reported as a
*measurement*, not a guarantee. The assertable contract that did survive was
**bounded consumption** — a different, deterministic property that happens to catch a
realistic regression. Lesson: decompose a vague goal ("fast") into the properties you
*can* pin down, and be honest that a residue stays measurement-only.

## 4. "Fixed" and "optimized" and "correct" are different oracles

- A correctness fix can be genuinely done while an optimization remains invisible to
  that oracle (you need a timed or scaling oracle for the latter).
- A fix can pass the tests and still be wrong where the tests are silent — the
  `chunked_even` negative-`n` divergence passed one test node and failed the full
  regression. Coverage (mutation testing) is the tool that surfaces "passes but
  unpinned."

## 5. Mature code is genuinely robust; null results are results

~18,000 fuzzing seeds against `more-itertools` HEAD found **zero** bugs. Every
candidate was traced to a test error or intended behavior, and none was promoted to a
"finding." Reporting zero honestly is the correct outcome; inventing a bug to have
something to ship would be the one unforgivable move.

## 6. Equivalent mutants and the limits of coverage

Mutation testing surfaces survivors, but a survivor may be an *equivalent mutant*
(behaviorally identical — e.g. `<` vs `<=` in a Dijkstra relaxation test, or a guarded
`== 0` vs `<= 0`). Triage separates these by differential testing, but the separation
is testing-strength, not proof — the equivalent-mutant problem is undecidable. So the
gate + triage are a **review aid**, never an automatic verdict, and they never silently
auto-merge.

## 7. The practical shape of a repair service

Running this against real bugs made the commercial reality concrete: the deliverable
customers actually need is **test coverage plus fixes**, not fixes alone — because an
auto-fix can pass a client's CI while being subtly wrong if their tests under-cover
(exactly the `chunked_even` failure mode). That is why the abstain/escalate machinery
(`overfit*.py`) and the coverage gate exist.

## 8. The ceiling belongs to the generator; the floor belongs to the problem

The `#616` multiset-partition work turned out to be the whole thesis restated in
combinatorics, in a domain with no verifier at all. A naive generator enumerates all
Bell(*n*) positional partitions — the **ceiling it can reach**, mostly waste on
duplicate-heavy input. The count of genuinely distinct partitions is far smaller; for
*n* identical elements it is exactly the integer-partition count *p*(*n*) — the **floor
the problem actually has**, fixed by the input's structure and independent of any
algorithm. The direct generator's ~15,000× speedup is nothing but the Bell(*n*)/*p*(*n*)
gap paid back: it tracks the floor instead of the ceiling.

That is the same split that organizes the repair loop — the generator sets what is
*reachable*, the structure of the problem sets what is *real* — surfacing in a place
where it could not be an artifact of how this system was built. It is not encoded
anywhere in the toolkit; it is a cross-domain confirmation of the principle, recorded
here because it is the cleanest instance of it in the whole body of work.

## 9. What VP ≠ VNP does and does not say about this architecture

The VP ≠ VNP proofs of 23 Nov 2026 (Anthropic; OpenAI) are, in this project's terms, a
proven case of a cheap verifier that does not yield a cheap generator: a VNP polynomial
is a cheap check summed over every candidate, and no poly-size algebraic circuit
computes the permanent (outside characteristic 2, where it equals the determinant). Six consequences for GVR were proposed and each was tested against a
pre-registered rule (`experiments/vpvnp/PREREG.md`, full results in `REPORT.md`):

1. **Strength over higher-order mutants is not predictable from first order** — rule met
   (survivor recall 0.55, CI 0.35–0.73), but 7 of 10 missed survivors were equivalent
   rewrites and no real gate decision changed. Shipped as a measurement aid only
   (`estimate_strength`).
2. **Report a bound, not a point** — supported. Exact intervals were calibrated (coverage
   0.987); at n = 50, up to 77 % of samples saw zero survivors while survivors existed,
   where a point estimate would claim 100 % strength.
3. **"Signed relations pin, tallies don't" — refuted as stated.** Signed-per-point and
   unsigned sum-of-squares checks accepted identical sets; the signed *aggregate*
   (Σ residuals = 0) was the worst verifier. The correct rule: **a verifier pins an answer
   only up to its invariance group, and aggregation adds invariances.** `probe_invariance`
   found the physics conservation check blind to all 11 rotations while the local gate
   reported AUTO_MERGE.
4. **An impossibility tier works where the generator is affine** — 0 false certificates in
   600 instances, 75 % of impossible instances certified; the blind spot is a
   rank-deficient basis with the target in span (`certify_affine`).
5. **Gate the spec as well as the candidate** — relation ablation localized 3/3 planted
   vacuous relations and flagged 3/3 weak samplers (candidate gate: 1/3 each), with no false
   alarms; it is weaker on weakened properties, so the two are complementary. Neither
   catches a spec that precisely encodes the wrong intent (`ablate_relations`).
6. **A proven floor is a guarantee, not a cost estimate.** The permanent's proven lower
   bound is quasi-polynomial (exp(Ω(log^{4/3} n))) against a ~2^n upper bound. A floor
   certifies the minimum work any method needs; it says nothing about what the best
   method actually costs.
