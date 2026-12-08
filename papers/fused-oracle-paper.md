# Fused Oracles: Cross-Checking Code, Mathematics and Physics

Dec 8, 2026 · Brett Goodwin · Archon Systems Division

**Abstract.** A fused oracle judges claims that span code, mathematics and physics with several checks, each drawing its truth from a different source: computer algebra, random evaluation, dimensional analysis, an independent implementation, and simulation or measurement of the physical system. We argue that fusion raises confidence only when checks fail independently, and test this in ten pre-registered studies. Against 212 random single-edit errors in 20 mechanics formulas, two worked examples per formula caught every error, units caught 67 %, and fusion added nothing. Against 73 structured errors, generated systematically (approximations stated as exact, identities true only under hidden assumptions, idealised models against richer behaviour), units, worked examples and in-regime testing together caught 11 %; adding one check with a different source of truth raised detection to 96 %. Checks sharing a source missed almost the same errors (phi 0.72 to 1.00). Four Claude models then answered 86 independently verified derivations blind: 5 of 516 answers were wrong, all from the smallest model, each wrong across the whole domain and caught by a single worked example. Asked for 29 numerical functions whose domains hold cancellation, overflow and near-degenerate cases, the models wrote 0 wrong functions in 174 when the regimes were stated and 1 in 116 when only definitions were given; that one was right on ordinary inputs and wrong on 8.7 % of the domain, and only full-domain tests, edge points and a majority vote caught it. On 36 generated problems whose answers could not be recalled, the error rate was no higher: 2 of 216 answers were wrong, both from one run of the smallest model, which dropped a term that vanished in every limit the study had chosen, so the limit checks passed it. Planting that kind of error in 122 verified references showed the cause is systematic: limits chosen by hand caught 61 % of dropped terms, fewer than the same number drawn at random (75 %), while taking every parameter to zero caught 98 %, with no false alarm on 725 correct answers. Without a reference, a blind checker model's answers for the reduced problems did as well: 98 % of planted errors and every real error caught, with 2.5 % of correct answers flagged, all of them by limits that converge too slowly for a single numerical check. On fresh synthetic data, re-checking a failing limit at a second extreme removed 97 % of such false alarms for power-law convergence, at the cost of 4.5 % of constant-factor errors, and did not help logarithms. A post-hoc search over check portfolios found full-domain random testing alone the best false-alarm-free choice when a reference exists (80 % mean detection across six error classes, at a quarter of the cost of every check). Of 60 pre-registered predictions and hypotheses, 26 were supported, 14 were not, and 20 could not be tested because the models made too few errors. Twenty-three errors in the studies' own checking code were caught and corrected, none changing a verdict; one was found by reading a model's code, and fourteen by two independent audits after the first write-up.

## 1. Introduction

No single kind of check catches every error in a claim about code, mathematics or the physical world, but several kinds of check together can, provided they fail in different ways. This paper proposes a fused oracle built on that condition and measures how much it buys.

Automated generators, language models above all, now produce code, derivations and physical models faster than people can check them. The generate, verify, repair (GVR) framework treats the verifier as the binding constraint: the generator decides what is reachable, the verifier decides what is trustworthy, and a weak verifier manufactures false confidence. GVR's earlier work charted an *oracle gradient*: code with a trusted reference can be pinned exactly, physics can be checked against data and conservation laws, and domains without a ground truth can only have incoherence removed.

Each rung of that gradient has a blind spot. A computer-algebra check needs the right formula to compare against. Random numerical testing refutes but rarely proves, and only covers the region it samples. Dimensional analysis is blind to any error that keeps the units right, such as a sign or a missing factor of two. Testing code against its specification passes whenever the specification itself is wrong. A simulation catches a wrong model only when the simulation does not share the model's assumptions.

The contributions are:

1. A **fused oracle** for claims that span code, mathematics and physics: five check families, each reporting what it can certify and how strongly (Section 2).
2. An **independence condition**: fusing checks raises confidence only when their failure modes are independent, and a fused verdict should report where each passing check came from (Section 3).
3. **Study 1**, a mutation study of random single-edit errors, measuring each check alone, fused, and by error type (Sections 4 and 5).
4. **Study 2**, a pre-registered study of systematically generated structured errors, measuring detection and how strongly checks that share a source miss together (Section 6).
5. **Studies 3 and 4**, pre-registered measurements of the errors four AI models make on 86 independently verified derivations (Section 7).
6. **An optimised oracle**: the cheapest check portfolio and order across six error classes, and a cost-ordered cascade in the GVR toolkit (Section 8).
7. **Study 5**, pre-registered measurements of numerical code written by four models, with and without the dangerous regimes stated (Section 9).
8. **Study 6**, pre-registered measurements on 36 generated problems whose answers cannot be recalled, and a way in which limit checks miss by construction (Section 10).
9. **Study 7**, a pre-registered comparison of ways to choose limits, on 370 planted dropped-term errors in 122 verified references (Section 11).
10. **Study 8**, the same comparison without a reference, with blind checker models supplying the answers of 374 reduced problems (Section 12).
11. **Study 9**, a pre-registered test, on 3,000 fresh synthetic formulas, of a second-extreme rule for slowly converging limits (Section 13).
12. **A robustness check** of Studies 7 to 9: an independent code audit, sensitivity to every arbitrary setting, and property-based tests of the released checker (Section 14).

## 2. The fused oracle

The oracle takes a claim, runs every check family that applies to it, and returns one verdict per family plus a combined verdict: rejected if any applicable family refutes the claim, otherwise accepted at the strength of the strongest family that passed. Each family is chosen because it fails differently from the others.

| Check family | What it compares | What a pass certifies | Blind spot |
| --- | --- | --- | --- |
| Symbolic | Claim against a reference expression, by computer algebra | Identity of the two expressions (decision by a CAS, not a formal proof) | Needs a correct reference; undecided for some expressions |
| Numeric | Both sides evaluated at random points | Agreement on the sampled region only | Errors outside the sampled region; refutes, rarely proves |
| Units | Physical dimensions (mass, length, time) of each side | Dimensional consistency | Any error that keeps units right: signs, constant factors, wrong functions of dimensionless angles |
| Code | An implementation against its formula | The code computes the formula it was written from | A wrong formula implemented faithfully |
| Data | The claim against an independent simulation or measurement | Agreement with the modelled physical system | Errors shared with the simulation's own assumptions |

Verdicts carry their strength. A symbolic pass on a formal system would be a proof; a computer-algebra pass is strong evidence; a numeric or data pass is evidence over what was sampled; a units pass is a necessary condition only. A fused report therefore says which families ran, which passed, and which of them could have caught the error class in question, rather than a bare "correct".

A prototype of the five checks ran on seven hand-written claims, five of them planted errors. All seven verdicts were right, and no single family caught all five errors. A sign slip passed units; a dimension error was invisible to the code check; an off-by-one in an implementation was invisible to everything but the code check; and a wrong projectile-range formula passed units and code and was caught only by simulation.

## 3. Independence is the whole argument

Fusing checks reduces the chance that an error survives only to the extent that the checks fail independently. If each family *i* misses a given error with probability *m\_i*, and the misses are independent, all of them miss with probability

```latex
P(\text{all miss}) = \prod_{i} m_i
```

Three checks that each miss one error in five then let through fewer than one in a hundred. When the misses are correlated, the product is an illusion: in the limit where every check is derived from the same source, the fused miss rate equals the single miss rate, however many checks are stacked.

The common way this happens is a **shared misconception**. One author, or one model, writes the claim, the code that implements it and the tests that check the code, all from the same wrong understanding. The code agrees with the claim, the tests agree with the code, and the units are consistent, because each was built from the same wrong formula. In the prototype, a projectile-range formula missing the factor of two inside the sine passed units and code exactly this way and was caught only by a simulation built from the equations of motion rather than from the formula.

This is the consensus limit GVR found earlier: agreement detects disagreement, not truth. Two design rules follow.

1. **Prefer checks with different sources of truth**: an algebraic identity, random evaluation, dimensional structure, an independent implementation, physical data. Several checks drawn from one source count as one.
2. **Report independence with the verdict.** A fused report names, for each passing check, what it was derived from, so a reader can see when three passes are really one.

## 4. Method

The study asks how often each check family, alone and fused, catches systematically injected errors. Five predictions were written down before it ran.

**Corpus.** Twenty correct formulas from classical mechanics: energies, momentum, pendulum and spring periods, free fall, projectile range, height and flight time, circular orbits, escape speed, work, power, impulse and uniform acceleration. Ten of them have an independent simulation.

**Errors.** Every single-edit mutation of each formula: a constant doubled, halved, sign-flipped or changed from 2 to 1; an exponent inverted, dropped, doubled or halved; sine and cosine swapped; one factor dropped; one factor moved between numerator and denominator. Mutants symbolically equal to the original, and duplicates, were removed, leaving 212 distinct wrong formulas.

**Checks**, grouped by where each draws its truth from:

| Check | Source of truth | Applied to |
| --- | --- | --- |
| Units | Dimensional structure (mass, length, time) | All 212 |
| Worked examples | Two textbook-style known values per formula (round inputs, angles of 45° and 30°) | All 212 |
| Data | Numerical integration of the equations of motion, at 3 random inputs, 0.1 % tolerance | 138 (formulas with a simulation) |
| Reference | An independent implementation at 200 random inputs | All 212 |
| Self-consistency | Code and tests both written from the claim itself | All 212 (fully correlated by construction) |

**Measures.** The fraction of errors each check catches; the fraction caught by fused checks (rejected if any applicable check fails); detection broken down by mutation type; and, for pairs of checks, the observed joint miss rate against the product of their single miss rates.

**Predictions** (fixed before the run):

1. Units catches fewer than 60 % of errors.
2. No check without a reference exceeds 90 %.
3. Units, examples and data fused catch more than any one of them.
4. Units and examples miss errors in a correlated way (direction not predicted).
5. Self-consistency catches nothing.

All code, the corpus and per-mutant results are in the GVR repository.

## 5. Results

Against random single-edit errors, one independent check with access to correct values is enough: two worked examples caught all 212 errors, and fusing them with other checks added nothing. Units alone caught 67 %. Three of the five predictions failed.

| Check | Errors caught | Rate |
| --- | --- | --- |
| Worked examples (2 per formula) | 212 of 212 | 100 % |
| Reference implementation (200 points) | 212 of 212 | 100 % |
| Data (simulation) | 138 of 138 | 100 % |
| Units | 142 of 212 | 67 % |
| Self-consistency | 0 of 212 | 0 % (by construction) |

No check raised a false alarm on the 20 correct formulas: every simulation agreed with its formula to within 0.1 % at all 30 sampled inputs, and every formula was dimensionally consistent.

### Predictions against outcomes

| Prediction | Outcome |
| --- | --- |
| 1. Units catches under 60 % | Not supported: 67 % (60 % on the simulated subset) |
| 2. No check without a reference exceeds 90 % | Refuted: worked examples and data each caught 100 % |
| 3. Fusion beats every single check | Refuted: fusion tied the best single check at 100 % |
| 4. Units and examples miss in a correlated way | Not testable: examples never missed |
| 5. Self-consistency catches nothing | Holds, by construction |

### Why random errors are easy

A single edit changes a formula's value almost everywhere, so any check that holds two correct values catches it. Units fails on exactly the classes it cannot see: every constant change, every sine-cosine swap, most sign flips, and about a third of dropped or moved factors, namely the dimensionless ones such as 2, π or a sine.

![Mutation study: 212 single-edit errors in 20 mechanics formulas](fused-oracle-figs/fig1-study1-units.png)

*Mutation study: 212 single-edit errors in 20 mechanics formulas*

### Where single checks fail

The errors that defeat a strong single check are structured, not random. The prototype's hand-built cases show four classes; they demonstrate that each class exists, not how common it is.

| Claim | Error class | Passed by | Caught by |
| --- | --- | --- | --- |
| √(x²) = x | True only on part of the domain | Numeric tests sampling x > 0; units | Symbolic |
| Range = v² sin θ / g, with code and tests written from it | Shared misconception | Units; code against its own formula | Data (simulation) |
| Sum 1 to n = n(n+1)/2, implemented as `sum(range(n))` | Implementation error | Not applicable to the formula checks: the formula is correct | Code against formula |
| Pendulum period = 2π √(L g) | Dimensional error | None | Units; data |

In each case the check that passed the error shared something with it: its sampling region, its source formula, or its level of description. The check that caught it drew its truth from somewhere else. That is the operational content of the independence condition in Section 3.

## 6. Study 2: structured errors

Structured errors defeat the cheap checks that caught everything in Study 1. Across 73 generated structured errors, units, worked examples and in-regime testing together caught 11 %; adding one check that draws its truth from somewhere else raised that to 96 %. Checks that share a source of truth missed almost exactly the same errors.

### Method

Six hypotheses were written down before the run. Three error classes were generated by fixed procedures, not chosen by hand.

- **S1, approximations stated as exact.** Eleven exact results, each with a standard small parameter: pendulum amplitude, v/c, height over planetary radius, launch height, source speed over sound speed, satellite-to-planet mass, angle, interest rate, height over scale height. The claims are the order-0 to order-3 Taylor truncations of each, stated as exact: 34 distinct claims, all wrong somewhere on the full domain.
- **S2, identities true only under a hidden assumption.** Twenty-eight expressions in real variables, rewritten by seven of sympy's forced transformations (expanding or combining logarithms, denesting powers, inverse-function collapse, simplifying as if positive). That gives 25 distinct claims. A dense real grid settles the truth: 13 claims fail somewhere on their domain and 12 are true there.
- **S3, idealised models against richer behaviour.** Eight textbook formulas (drag-free projectile range, height and flight time, drag-free fall, simple pendulum, massless spring, sliding instead of rolling, undamped oscillator), each against a richer system in 5 realistic scenarios: 40 claims. A claim counts as an error where ideal and rich differ by more than 1 %: 26 of the 40.

The checks again differ by their source of truth: units; two worked examples at 3 significant figures (inside the small-parameter regime for S1, positive values for S2, the ideal model for S3); random testing in the typical regime; random testing over the full domain; symbolic simplification with positive and with real variables (S2); a simulation of the ideal model and noisy measurements of the rich one (S3).

### Results

| Check | S1 approximations (34 errors) | S2 hidden assumptions (13 errors) | S3 idealised models (26 errors) |
| --- | --- | --- | --- |
| Units | 0 % | not applicable | 0 % |
| Worked examples | 12 % | 23 % | 0 % |
| Typical-regime random tests | 12 % | 23 % | not applicable |
| Symbolic, positive variables | not applicable | 23 % | not applicable |
| Ideal-model simulation | not applicable | not applicable | 0 % |
| Full-domain random tests | 100 % | 77 % | not applicable |
| Symbolic, real variables | not applicable | 100 %, but 8 of 12 true claims also rejected | not applicable |
| Noisy rich-model data | not applicable | not applicable | 100 %, but 2 of 14 true claims also rejected |

In S3 the units, worked-example and ideal-simulation passes hold by construction, since all three are derived from the ideal model; that is the shared-source case at its most direct. Full-domain random testing missed three S2 errors, such as (x^a)^b = x^(ab), which fail only at isolated values a random sample essentially never hits.

![Study 2: 73 structured errors in three generated classes. Independent check: full-domain random tests (S1, S2) or noisy rich-model data (S3)](fused-oracle-figs/fig2-study2-structured.png)

*Study 2: 73 structured errors in three generated classes. Independent check: full-domain random tests (S1, S2) or noisy rich-model data (S3)*

### Hypotheses against outcomes

| Hypothesis | Outcome |
| --- | --- |
| H1. In S1, examples and typical tests each miss over 50 %; full-domain tests catch at least 90 % | Supported: each missed 88 %; full-domain caught 100 % |
| H2. In S2, positive-value tests and positive symbolic each miss at least 80 %; a full-domain check catches at least 90 % | Not supported: they missed 77 %; full-domain random tests caught 77 %; real symbolic caught 100 % only by also rejecting two thirds of true claims |
| H3. In S3, every ideal-derived check misses at least 90 %; rich data catches at least 80 % | Supported (the ideal-derived misses by construction): 100 % missed; data caught 100 % |
| H4. Same-source checks miss jointly at over 1.5 times the independence rate | Not supported, and could not have been: that ratio cannot exceed one over the larger miss rate, 1.13 in S1 and 1.30 in S2. The observed ratios sat at those ceilings |
| H5. The cheap set catches under 50 %; one independent check lifts it above 90 % | Supported overall (11 % to 96 %); in S2 alone the lift reached only 77 % |
| H6. Study 1's worked examples stay at or above 95 % with one example, or with 3-significant-figure tolerance | Supported: 95.8 % with one example, 100 % at 3 significant figures |

### Same source, same misses (post hoc)

Because the pre-registered H4 statistic was capped, a correlation measure was added after the run and is labelled as such. Over the errors, the phi coefficient between two checks' miss indicators was 0.72 for worked examples and typical tests in S1, and 1.00, perfect, for worked examples, positive-value tests and positive symbolic in S2. Checks drawing on different sources had phi of 0.30 or less, or never missed together at all.

### Two more harness errors

The study caught two errors in its own checking code, both fixed before the results above. In S1, sympy wrote some truncations with absolute values, which the units checker did not handle; it crashed and the crash was counted as a catch, crediting units with four errors it never detected. In Study 1, the comparison used an absolute tolerance for values below 1, so 0.5 % became "anything under 0.005" for accelerations near 10⁻⁶. Correcting it left every published Study 1 number unchanged. The one-example robustness figures moved by under 3 points.

With one example, the nine errors Study 1 still missed all sat at textbook round numbers: L = 1 m, where every power of L is 1, and θ = 45°, where sin θ = cos θ and sin 2θ = 1. Round example values are degenerate points.

## 7. Studies 3 and 4: errors made by real models

Studies 1 and 2 used errors we generated, so they show which error classes defeat which checks but not which classes real generators produce. Studies 3 and 4 measure that directly, with AI models as the generators.

### Method

Both studies were pre-registered before any answer was collected. Study 3 posed 42 textbook derivations in mechanics, electromagnetism, fluids, thermodynamics and calculus. Study 4 posed 44 less standard ones: off-centre pivots, a block on a sliding wedge, quadratic drag, a rocket climbing against gravity, Hohmann transfers, the centroid of a conical frustum, the field at the centre of a hairpin wire. Every reference answer was re-derived by a route that does not start from it: integration from first principles, force or energy equations solved by computer algebra, or numerical simulation.

Fresh AI agents answered each set blind: Claude Haiku in several runs, Claude Sonnet and Claude Opus once each, giving answers only, with no working and no tools. An answer counts as wrong if its relative error exceeds 0.5 % anywhere in 2,000 points of the full domain. The checks are those of Section 6 plus two that need no reference answer: a known limiting case (37 of the 86 problems have one) and consensus, which flags an answer that disagrees with any other run. A pre-registered stopping rule added two Haiku runs when the first four produced fewer than 10 wrong answers; it fired in both studies. One run in each study ended without returning its answers and was replaced by a fresh run rather than prompted again.

### Results

| Study | Runs | Answers | Wrong | Haiku | Sonnet | Opus |
| --- | --- | --- | --- | --- | --- | --- |
| 3: textbook | 6 | 252 | 2 | 2 of 168 | 0 of 42 | 0 of 42 |
| 4: less standard | 6 | 264 | 3 | 3 of 176 | 0 of 44 | 0 of 44 |
| Both | 12 | 516 | 5 (1.0 %) | 5 of 344 (1.5 %) | 0 of 86 | 0 of 86 |

The five wrong answers: two Haiku runs, independently, gave a thin spherical shell rolling down an incline the solid cylinder's acceleration (2/3 g sin θ instead of 3/5); one gave a ball rolling in a bowl a period too short by a factor of √2; one gave the maximum speed on a banked curve where the minimum was asked, with the friction terms' signs swapped; and one wrote c²H where cH belongs in a paraboloid's surface area.

![Studies 3 and 4: checks against the five wrong answers four models gave in 516 blind attempts](fused-oracle-figs/fig3-studies3-4-checks.png)

*Studies 3 and 4: checks against the five wrong answers four models gave in 516 blind attempts*

### Real errors were global

Every wrong answer was wrong at 99.9 to 100 % of the domain: a wrong coefficient, a swapped sign or a wrong power, never a formula right in one regime and wrong in another. On these problems real model errors therefore sit in Study 1's regime, not Study 2's: a single worked example catches each one, at the first point evaluated. Units caught only the answer that broke dimensions.

### A limiting case tests one slice

The banked-curve error shows the limit of limits. The maximum-speed and minimum-speed formulas both reduce to √(rg tan θ) without friction, so the limiting-case check passed the wrong answer. A known limit is a source of truth only about the limit.

### Shared errors exist

The two Haiku runs that missed the shell made the same mistake. Consensus still flagged it, but only because the other four runs were right, and it also flagged 19 correct answers for disagreeing with a wrong one. A majority vote, tried after the fact, caught all five errors with no false alarms; it would fail as soon as a majority shared an error.

### Hypotheses

The pre-registered hypotheses were those of Study 3 in both studies. Hypotheses about detection needed at least 10 wrong answers, and neither study reached that. Study 4's pre-registration says such hypotheses are reported as untested; Study 3's did not say, and the same rule is applied to it.

| Hypothesis | Outcome |
| --- | --- |
| H1. Units catch at most 30 % of wrong answers | Untested in both: 0 of 2 and 1 of 3 |
| H2. Two worked examples catch at least 90 % | Untested in both: 2 of 2 and 3 of 3 |
| H3. Reference-free checks together catch at least 70 % | Untested in both: 2 of 2 and 3 of 3, all through consensus |
| H4. At least 10 % of wrong answers are shared with another run | Untested in both: 2 of 2 in Study 3, 0 of 3 in Study 4 |
| H5. Symbolic equality false-alarms on at most 10 % of correct answers | Supported in both: 2.0 % (5 of 250) and 1.5 % (4 of 261) |
| H6. Haiku errs more often than Sonnet and Opus | Supported by the pre-registered rule in both (1.2 % and 1.7 % against none), but not significant: pooled Fisher exact p = 0.17 |

### Three more harness errors

The checking code was wrong three more times, each time caught before any result depended on it. A pre-collection fix that combined logarithms for the units check also moved coefficients into exponents, reading u log(m₀/m\_f) as log((m₀/m\_f)ᵘ); on the collected answers it rejected 20 correct ones, and it was narrowed before analysis. In verifying the references, computer algebra twice returned the negative root of a force balance, and one simulated landing fired at launch; both made correct references look wrong and were fixed.

## 8. Optimising the oracle

This section is post hoc. With each check's cost measured in this harness and detection recorded across six error classes (Study 1, Study 2's three classes, and Studies 3 and 4), we searched every subset of checks for the highest mean detection across classes under a cap on false alarms, then every ordering of that subset for the lowest expected cost when a candidate stops at its first failing check. Each class weighs equally, because a user does not know in advance which kind of error they face. Running every check costs 70 ms per correct answer.

| False-alarm cap | With a reference | Without a reference |
| --- | --- | --- |
| None allowed | Full-domain random tests: 80 %, 17 ms | Units: 17 %, 0.3 ms |
| Up to 15 % in any class | Measured data, then full-domain tests: 96 %, 19 ms | Units, data, consensus: 66 %, 15 ms |
| No cap | Adds real-domain symbolic: 100 %, 28 ms, rejecting 8 of 12 true identities | Unchanged: 66 % |

Three results follow. With a reference, one well-placed check beats a stack: full-domain random testing alone reaches 80 % at a quarter of the cost of every check. Without a reference the oracle is weak, and the only reference-free source that reaches the structured classes is measured data. And order matters more than membership for cost: real model errors are caught by worked examples, so placing units and examples before full-domain testing cuts the expected cost of rejecting a real error from 17 ms to 0.55 ms, about 30 times cheaper, while correct answers pay 0.6 ms more.

The classical rule for ordering checks sorts them by cost divided by rejection probability, and is optimal when checks fail independently \[12, 13\]. Here they are strongly dependent, so the order should be fitted to observed catches. Version 0.4.0 of the GVR toolkit \[11\] adds this as a cost-ordered cascade: each stage records its cost and its source of truth, the cascade stops at the first failure, warns when fewer than two sources are present, and can re-order itself either by the classical rule or from observed catches.

## 9. Study 5: numerical code written by models

Studies 3 and 4 found real errors rare and global. Code is where regime errors should appear: a formula typed straight in is right for ordinary inputs and wrong where values cancel, overflow or underflow. Study 5 asked models for 29 numerical functions, 25 with such a trap inside the stated domain and 4 controls without one. The traps include log(1 + x) for x near 1e-300, the smaller root of a quadratic whose roots differ by eight orders of magnitude, the area of a needle-shaped triangle, the great-circle distance between nearly coincident points, the normal distribution's far tail and the cube root of a negative number. Each function had to stay within a relative 1e-9 of the exact value across its stated domain.

### Method

Both parts were pre-registered. References come from each function's definition at 60 digits, and each agrees with a 150-digit evaluation to 1e-25. Before collection, a careful implementation passed every function and naive textbook formulas failed 25 of 29, showing the specification achievable and the traps real. Model code ran only in a separate interpreter. The ground truth is 3,000 random points across the stated domain plus fixed edge points. The checks are two worked examples, typical-range and full-domain tests, the edge points, identities the function must satisfy, known limiting forms, sanity (finite, signed, bounded and monotone as stated), and consensus and majority vote across runs. Study 5 stated each domain. Study 5b, pre-registered after Study 5's first four runs, gave only each function's definition and judged the code against the same ground truth.

### Results

| Study | Runs | Functions | Wrong |
| --- | --- | --- | --- |
| 5: regimes stated | 6 (Haiku 4, Sonnet, Opus) | 174 | 0 |
| 5b: definitions only | 4 (Haiku 2, Sonnet, Opus) | 116 | 1 |

No check raised a false alarm on a correct function, except consensus, which flagged three correct 5b functions for disagreeing with the wrong one. Every run used the standard remedies without being asked: log1p and expm1, the sign-chosen quadratic formula, Kahan's triangle formula, the arithmetic-geometric mean for the pendulum, the complementary error function and asymptotic series for the tails, Stirling corrections for binomial coefficients. The Opus module in 5b went further, with error-free product transformations and double-double arithmetic.

![Real model errors across Studies 3 to 6: 8 wrong in 1,022 answers and functions](fused-oracle-figs/fig4-real-error-rates.png)

*Real model errors across Studies 3 to 6: 8 wrong in 1,022 answers and functions*

### The one error was the structured kind

The wrong function was a Haiku great-circle distance using the Vincenty formula without rewriting its numerator, which cancels for nearby points. It was wrong on 8.7 % of the domain. Two worked examples, typical-range tests, the symmetry relation and the sanity checks all passed it; full-domain tests, edge points and the majority vote caught it. This is Study 2's pattern, now from a real generator: checks drawn from the ordinary regime missed an error that lives elsewhere.

### A model found a trap the design missed

log(sinh x) crosses zero at x = asinh 1, about 0.881, where relative accuracy needs care. The design never noticed. The ground truth samples nowhere near that point, and the careful implementation that proved the specification achievable fails there. The Opus module in Study 5 handled the zero with a 200-bit expansion; in 5b, Opus and Sonnet both did, unprompted. Probed afterwards, every other module, the careful one included, fails within 1e-8 of the zero. A ground truth built from random points has the blind spot random testing has: isolated points.

### Hypotheses

| Hypothesis | Outcome |
| --- | --- |
| H1. Worked examples miss at least 50 % of wrong functions | Untested in both (0 and 1 wrong; 10 needed). They missed the one error |
| H2. Typical-range tests miss at least 50 % | Untested in both. They missed the one error |
| H3. Full-domain tests and edge points catch at least 90 % | Untested in both. They caught the one error |
| H4. Reference-free checks catch at least 60 % with at most 5 % false alarms | Untested in both. The majority vote caught the one error with no false alarms |
| H5. Trap functions err at least three times as often as controls | Not supported in Study 5 (no errors); met by the rule in 5b on one error, 1 of 100 against 0 of 16, Fisher exact p = 1 |
| H6. Haiku errs more often than Sonnet and Opus | Not supported in Study 5 (no errors); met by the rule in 5b on one error, p = 1 |
| H7. In 5b, trap functions err at least 20 points more often than in Study 5 | Not supported: 1 % against 0 % |

### Three more harness errors

Before collection, the self-test exposed two errors in the harness: a relation sampler drew points outside the stated domain, and references computed in worker threads shared one global precision setting, so a correct function failed intermittently. Both were fixed, and repeated runs then gave identical results. The third is the missed zero above, found in a model's code. One Study 5 Haiku run reported a tool use where the others reported none; it is kept and flagged, and it had no errors.

## 10. Study 6: generated problems no one has seen

Studies 3 to 5 found real model errors rare, but their problems appear in some form in textbooks and libraries, so the low rate could reflect recall rather than derivation. Study 6 generated problems whose answers cannot be looked up: twelve composite rigid bodies, each swinging about a fixed pivot. They include a disk with an off-centre hole pivoted at its centre or at its rim, L- and T-shaped pairs of unequal rods, a pendulum whose bob turns freely on its axle, and a half-disk carrying a point mass. Each body has three questions: its moment of inertia about the pivot, its small-oscillation period, and its maximum angular speed after release with the centre of mass level with the pivot. That gives 36 problems.

### Method

Each reference was assembled from the body's parts and checked against a calculation from geometry alone: numerical integration of the mass distribution, with the period and angular speed measured by simulating the pendulum. All 36 agreed to better than 1 part in 10,000. The protocol, checks and definition of a wrong answer (relative error above 0.5 % anywhere in 2,000 full-domain points) were those of Studies 3 and 4, with majority vote added and self-tested before collection. Haiku answered twice, and Sonnet and Opus once each, with no working and no tools. Fewer than 10 answers were wrong after those four runs, so the pre-registered stopping rule added two more Haiku runs. Four Haiku agents ended without returning answers, one of them stopped by an API rate limit, and each was replaced rather than re-prompted, as the pre-registration requires. The likely cause is the prompt's instruction to use no tools, which some runs also applied to handing back their report; the prompt was kept unchanged so that runs stay comparable.

### Results

| Model | Answers | Wrong | Rate (95 % CI) |
| --- | --- | --- | --- |
| Haiku (4 runs) | 144 | 2 | 1.4 % (0.2–4.9) |
| Sonnet | 36 | 0 | 0 % (0–9.7) |
| Opus | 36 | 0 | 0 % (0–9.7) |
| All | 216 | 2 | 0.9 % (0.1–3.3) |

Both wrong answers came from one Haiku run, on the same body: the L-shape, whose second rod sticks out sideways from the end of the first. For its period and its maximum angular speed, that run took the centre of mass's distance from the pivot to be its component along the first rod alone, dropping the second rod's sideways offset. The period was wrong by up to a factor of 11 and the angular speed by up to 92 % across the domain. Worked examples, typical-range and full-domain tests, symbolic equality and majority vote all caught both answers; units and limits passed them. No check raised a false alarm on the 214 correct answers except symbolic equality, which failed to prove 42 correct answers (20 %) equal to their references. Most of those wrote nested square roots in a different but equivalent form.

The error rate was no higher than on the textbook problems of Studies 3 to 5, which had 6 wrong in 806 (Fisher exact p = 0.68). Across Studies 3 to 6, 8 of 1,022 answers and functions were wrong (0.8 %, 95 % CI 0.3 to 1.5 %).

### Hypotheses

With 2 wrong answers, below the pre-registered minimum of 10, the four detection hypotheses could not be tested. Their counts are reported for completeness only.

| Hypothesis | Threshold | Result | Verdict |
| --- | --- | --- | --- |
| H1 At least 10 % of answers wrong | ≥ 10 % | 0.9 % (0.1–3.3) | Not supported |
| H2 Units catch at most 30 % of wrong answers | ≤ 30 % | 0 of 2 | Untested |
| H3 Two worked examples catch at least 90 % | ≥ 90 % | 2 of 2 | Untested |
| H4 Reference-free checks catch at least 70 %, false alarms at most 5 % | ≥ 70 %, ≤ 5 % | 2 of 2; 0 of 214 | Untested |
| H5 At least 10 % of wrong answers shared with another run | ≥ 10 % | 0 of 2 | Untested |
| H6 Haiku errs more than Sonnet and Opus | Haiku higher | 1.4 % against 0 % and 0 % | Supported on the point estimate |

H6 meets its pre-registered criterion, but the difference is not evidence of anything: two errors give a one-sided Fisher exact p of 0.64 against each larger model.

### Recall does not explain the low error rate

Answers to these problems could not be recalled, yet the error rate matched Studies 3 to 5. Each problem, though, is built from textbook parts (the parallel-axis theorem, standard moments of inertia, energy conservation), so composing known parts does not trouble current models either. Derivations that need a genuinely new idea remain untested.

### Limits chosen where the error vanishes

The two limits pre-registered for the L-shape, the second rod's mass going to zero and its length going to zero, are exactly the limits in which the second rod's sideways offset vanishes. The dropped term is therefore zero in every limit the check tried, and the check could not see it. Post hoc, the other two limits, the first rod's mass going to zero and its length going to zero, keep the offset and separate the wrong answer from the reference. The same applies to any check built from limits: taking away the part a problem adds tests everything except what the problem adds. Limits should include ones where each term dominates, not only ones where parts disappear.

## 11. Study 7: which limits catch a dropped term?

In Study 6 a model dropped a term and the limit check passed it, because the limits chosen for that problem removed the part the term came from. Real errors are too rare to test whether this is systematic, so Study 7 planted errors of that kind and compared ways of choosing limits. It was pre-registered, and the pre-registration was committed to the repository before any planted error was generated.

### Method

The corpus was the 122 verified references of Studies 3, 4 and 6. For every sum in a reference, and every term of that sum, one planted error dropped that term from that one occurrence of the sum. Of the resulting errors, 370 (across 90 problems) differed from the reference by more than 0.5 % somewhere in the full domain; the rest were equivalent and excluded.

Three strategies chose the limits:

- **Stated**: the limits chosen by hand, before Studies 3, 4 and 6 ran, for the 71 problems that have them.
- **Zeros**: every parameter to zero, one at a time.
- **Zeros and infinities**: every parameter to zero, and every dimensional parameter to infinity.

All three used the procedure the stated limits already used. One parameter was set to an extreme value, the others were drawn from their typical ranges, and an answer failed if its ratio to the expected limiting value differed from 1 by more than 10⁻³. The expected value came from the reference, standing in for the known answer of the simpler problem that the limit leaves. Only the choice of limits differed. As a check of the implementation, the stated strategy reproduced the original harness's limit verdict on all 426 model answers that have stated limits.

### Results

Taking every parameter to zero caught 361 of all 370 planted errors (97.6 %), and adding infinite limits caught one more. On the 300 errors in problems that have hand-chosen limits, those limits caught 184 (61 %) and every parameter to zero caught 294 (98 %). The mechanical strategy caught 112 errors the hand-chosen limits missed; they caught 1 that it missed. The hand-chosen limits also did worse than the same number of limits drawn at random from the mechanical pool. Their choice, not just their number, cost detection.

![Study 7 (study7_results.json, after the audit corrections): 300 planted errors in the 68 problems with stated limits; the random row is the exact mean over all draws](fused-oracle-figs/fig5-study7-limits.png)

*Study 7 (study7_results.json, after the audit corrections): 300 planted errors in the 68 problems with stated limits; the random row is the exact mean over all draws*

Units caught none, because a dropped term has the same dimensions as the sum it came from. No strategy raised a false alarm on any of the 725 correct model answers from Studies 3, 4 and 6, although every extreme lies outside the problem's stated domain. The 8 planted errors that no strategy caught each dropped a term that stays small in every limit the constraints allow, such as the hole's r⁴ term when the hole must stay inside the disk.

The real errors show the same pattern. Seven wrong model answers from Studies 3, 4 and 6 had passed the hand-chosen limits or had none. Taking every parameter to zero caught all seven.

### Hypotheses

| Hypothesis | Threshold | Result | Verdict |
| --- | --- | --- | --- |
| H1 Units catch at most 5 % of dropped terms | ≤ 5 % | 0 of 370 (0–1.0 %) | Supported |
| H2 Zeros and infinities catch more than stated limits | one-sided McNemar p < 0.05 | 112 against 1; p = 10⁻³²; +37 points (31–43) | Supported |
| H3 Stated limits catch fewer than the same number drawn at random | below the random mean | 61 % against 75 %; −14 points (−8 to −20) | Supported |
| H4 Zeros and infinities catch at least 90 % | ≥ 90 % | 97.8 % (95.8–99.1) | Supported |
| H5 False alarms on correct answers at most 2 % | ≤ 2 % | 0 of 725 (0–0.5 %) | Supported |
| H6 Infinite limits add at least 5 points over zeros | ≥ 5 points | +0.3 points (0–0.9) | Not supported |

Intervals for differences come from a bootstrap over problems, since planted errors in one problem are not independent. H6 failed because limits at zero already caught nearly everything: infinite limits caught one planted error that zeros missed, at almost twice the number of limits.

### Why hand-chosen limits miss

A person choosing a limit picks one whose answer they know: remove the part the problem added, and a textbook case is left. That is the limit in which the added part's terms vanish, so it tests everything except what the problem added, and that is where a derivation is most likely to go wrong. Taking every parameter to zero has no such preference. Some of its limits remove the added part, but others remove the original part and leave the added one dominant. The lesson for an oracle is mechanical: take every parameter to zero, not the few limits that come to mind. The GVR toolkit now does this by default (gvr.limits, version 0.5.1). It reports any limit whose reduced answer is unknown as unchecked rather than passed, and on Study 7's data it catches 361 of the 370 planted errors, as the study did, with no false alarm on the 725 correct answers.

### What it does not show

The mechanical strategies assume the answer to every reduced problem is known; here the reference supplied it. For a hand-checker this is a real cost: zeros need three times as many known answers as the stated limits, and some reduced problems are as hard as the original. The planted errors are one type, chosen because it is the type Study 6 found, and generated by dropping terms from one canonical form of each reference. A model could make the same mistake in a form these errors do not cover. Because the expected values come from a reference, the seven real errors say only that the stated limits were the wrong limits, not that a reference-free checker would have caught them.

## 12. Study 8: mechanical limits without a reference

Study 7 took every limit's expected value from the reference, which a real checker does not have. Study 8 removed the reference: a checker model, which never saw a reference or a candidate, supplied the answer of each reduced problem. The pre-registration was committed before any checker answered.

### Method

For each of the 122 problems and each parameter whose zero limit Study 7 could evaluate (374 items), a checker was given the problem text and the parameter. It was asked for the leading behaviour of the answer as that parameter goes to zero, or UNKNOWN. Opus served as a strong checker and Haiku as a weak one, one run each, split into three batches. Each run was allowed one tool use, reading its own prompt file, and every run kept to that. A reduced answer counted as correct if the reference passed it under Study 7's procedure. The checks themselves used gvr.limits as released: Study 7's 370 planted errors, the 725 correct model answers and the 7 real errors were each compared with the checker's reduced answers.

### Results

| Checker | Reduced answers correct | Planted errors caught | Real errors caught | Correct answers flagged |
| --- | --- | --- | --- | --- |
| Opus | 371 of 374 | 361 of 370 (97.6 %) | 7 of 7 | 18 of 725 (2.5 %) |
| Haiku | 370 of 374 | 361 of 370 (97.6 %) | 6 of 7 | 17 of 725 (2.3 %) |

Without a reference, Opus's reduced answers caught as many planted errors as the reference did in Study 7, and every real error. Neither checker ever answered UNKNOWN.

All of Opus's false alarms came from three reduced answers graded wrong, and none of the three is actually wrong. Each gives the correct leading behaviour of a limit that converges slowly: logarithmically (a rocket's final mass going to zero), like a square root (gravity going to zero under quadratic drag), or like a small fractional power (an adiabatic work integral). At the extreme value the check uses, the neglected terms still exceed its 10⁻³ tolerance, so the right leading behaviour fails, and every correct answer checked against it is flagged. The false alarms come from the numerical procedure, not from the checker's physics. Haiku shared two of those cases and made one genuine error, discussed below.

### Hypotheses

| Hypothesis | Threshold | Result | Verdict |
| --- | --- | --- | --- |
| H1 Opus's answers catch at least 80 % of planted errors | ≥ 80 % | 97.6 % (95.4–98.9) | Supported |
| H2 Opus's answers flag at most 5 % of correct answers | ≤ 5 % | 2.5 % (1.5–3.9) | Supported |
| H3 Opus without a reference beats hand-chosen limits with one | one-sided McNemar p < 0.05 | 296 against 184 of 300; 113 against 1; p = 10⁻³²; +37 points (31–43) | Supported |
| H4 At least 90 % of Opus's reduced answers correct | ≥ 90 % | 99.2 % (97.7–99.8) | Supported |
| H5 Haiku's reduced answers wrong more often than Opus's | one-sided Fisher p < 0.05 | 4 against 3 of 374; p = 0.50 | Not supported |
| H6 Haiku's answers flag more than 5 % of correct answers | > 5 % | 2.3 % (1.4–3.7) | Not supported |

H5 and H6 failed because the weak checker was nearly as good as the strong one: reduced problems are easier than the problems they come from.

The scoring code had an error, found before the write-up. It graded each reduced answer on different random points from those used to flag candidates, so P40's slowly converging limit was graded correct while every correct P40 answer was flagged. Grading on the same points fixed it (ledger entry 24 in the repository). The correction moved H4 from 99.5 % to 99.2 % and H5's p from 0.34 to 0.50; no verdict changed.

### Three things the numbers hide (post hoc)

**Many reduced answers were the full answer.** For 158 of the 374 items (42 %), each checker gave the full answer, usually because the parameter only scales it (gravity in a period, a constant in front of a field). Such an item is not a limit check but a second, independent solution compared at one point. Using only genuinely reduced answers, the checks still caught 321 of 370 planted errors (87 %) and 6 of 7 real errors, with the same false alarms. That 87 % is the fairer measure of limit checking alone, and it is still well above the 61 % that hand-chosen limits reached with a reference.

**A second, smaller extreme removes most false alarms.** Checking each failing limit again at a far smaller extreme (10⁻¹² against 10⁻⁷), and failing it only if the deviation has not halved, cut Opus's false alarms from 18 to 6 without losing a single detection on these data. The 6 that remain are the logarithmic case, which converges too slowly for any practical extreme. A checker should look at a failing limit's convergence before trusting it.

**The weak checker shared a generator's error.** Haiku's one genuinely wrong reduced answer was the rolling ball in a bowl, with 7/10 where 7/5 is right. One Haiku run in Study 4 had given exactly that wrong period. Haiku's checker, holding the same misconception, passed it; Opus's checker caught it. In a single case, this is the independence condition of Section 3: a check that shares the generator's mistake cannot see it.

## 13. Study 9: does a second extreme fix slow convergence?

Study 8's false alarms came from correct leading behaviours that converge slowly, and a rule found after the fact removed most of them. That rule was tuned on the data it was found in, so Study 9 tested it on fresh data. It also tested a cost the rule was expected to carry: a wrong answer whose deviation happens to shrink between two extremes would pass.

### Method

The pre-registration fixed the generator and its random seed before any data existed. It generated 1,000 random formulas in each of three families, as one parameter goes to zero:

- **Slow power:** a power-law leading term times a correction that vanishes like a power between 0.05 and 1.
- **Fast power:** the same, with the correction vanishing like a power between 1 and 3.
- **Log:** a logarithm plus a constant.

The known answer was the exact leading behaviour. Each formula was checked three ways: as itself (correct); multiplied by a constant between 0.8 and 1.25 (a constant error); and, for the power families, with its exponent shifted by 0.02 to 0.3 (an exponent error). Two rules were compared using gvr.limits:

- **Single check:** one check at 10⁻⁷, the default.
- **Second extreme:** re-check a failing point at 10⁻¹², and pass it if the deviation has at least halved.

The decision was also fixed in advance: the second rule stays an option, off by default, whatever the result.

### Results

| Family | Candidate | Single check flags | Second extreme flags |
| --- | --- | --- | --- |
| Slow power | correct | 331 of 1,000 | 9 |
| Slow power | constant error | 999 | 954 |
| Slow power | exponent error | 1,000 | 1,000 |
| Fast power | correct | 0 | 0 |
| Fast power | constant or exponent error | 2,000 of 2,000 | 2,000 |
| Log | correct | 1,000 of 1,000 | 1,000 |
| Log | constant error | 996 | 906 |

On slowly converging power laws, the second extreme removed 97 % of false alarms, from 331 to 9. Its cost was that it let through 45 of the 999 constant errors the single check caught (4.5 %); some of them were 23 % off. On fast corrections it changed nothing. On logarithms it did nothing for false alarms and lost 9 % of constant errors. For logarithms the single check is useless as specified: it flagged every one of 1,000 correct answers, because a logarithm's leading term is never accurate to 10⁻³ at any practical extreme. A logarithmic limit needs its known answer to include the constant beside the logarithm. That also explains Study 8's remaining false alarms.

| Hypothesis | Threshold | Result | Verdict |
| --- | --- | --- | --- |
| H1 Slow power: the second extreme at most halves false alarms | ≤ 0.5 × single | 9 against 331 | Supported |
| H2 Fast power: no rule flags more than 1 % of correct answers | ≤ 1 % | 0 and 0 of 1,000 | Supported |
| H3 The second extreme keeps at least 95 % of constant-error catches | ≥ 95 % | 95.5 % (94.7–96.2; 2,860 of 2,995) | Supported |
| H4 The second extreme keeps at least 99 % of exponent-error catches | ≥ 99 % | 100 % (2,000 of 2,000) | Supported |
| H5 Log: the second extreme removes under 25 % of false alarms | < 25 % | 0 % | Supported |
| H6 Slow power: the second extreme loses at least 5 % of constant-error catches | ≥ 5 % | 4.5 % | Not supported |

H6 failed narrowly: the cost was real, 4.5 % (3.3–6.0), but just under the threshold set for it. Both H3's and H6's intervals include their thresholds, so neither verdict can be told apart from its threshold; the pre-registration promised these intervals and the first write-up omitted them. A second independent audit also showed that four of the six hypotheses (H1, H2, H4, H5) follow from the generator's ranges and could have been computed on paper: Study 9 confirms that the code implements the rule, and its empirical content is the cost on constant errors. As fixed in advance, the option stays off in gvr.limits, whose documentation now states these numbers.

## 14. Robustness of Studies 7 to 9

Studies 7 to 9 rest on one author's code and on settings chosen once. Three further tests asked whether their conclusions survive scrutiny of both: two independent audits, a sensitivity analysis and property-based tests.

### An independent audit

A fresh agent was given the code, the pre-registrations and the data, but none of the reasoning behind them, and asked to find bugs on the assumption that some existed. It found nine, and reproduced each.

Four in the study code changed reported numbers:

- Dropping a term removed it from every identical copy of a repeated sum, so 16 planted errors were not the pre-registered type. Fixed, there are 370 errors rather than 350.
- Two hand-chosen limits whose targets lie exactly on a constraint boundary were never evaluated. They are now approached from inside.
- Units counted a planted error that had collapsed to the constant 0 as a catch. Units caught nothing, not 2 %.
- The post-hoc convergence rule passed answers that were undefined at the first extreme. With that fixed, its cost on Study 8's data is zero catches, not thirteen.

Four more were in gvr.limits itself, and each could pass a wrong answer: float underflow taking the “exactly zero” branch, numpy complex values cast to real, a pass when no limit had been checked, and an unvalidated confirmation extreme. All four are fixed in version 0.5.1, with a regression test for each. The ninth is a latent imaginary-part threshold in the shared evaluation code; it changed no result and was left as it is so that Studies 3 to 6 still reproduce.

Sections 11 and 12 report the corrected numbers, and the pre-registrations record the corrections. No hypothesis verdict changed. The lesson is the more uncomfortable one: the author's own doubt-the-verifier discipline had missed all nine, and an outside reader without the author's assumptions found them in under twenty minutes.

A second audit, by another fresh agent, covered Study 9, the sensitivity runs and the tests. It found five more problems, none changing a published number:

- **Confirmation overflow.** A ratio that overflowed to infinity let the confirmation option pass a wrong answer. This was the same comparison of infinity with infinity fixed in the post-hoc script, never carried into the library.
- **Unvalidated shrink.** The shrink factor was not checked.
- **Zero points never re-checked.** Points whose expected value is exactly zero were never re-checked.
- **Missing intervals.** Study 9's pre-registered intervals were missing.
- **Blind tests.** The test suite could not see six kinds of bug, among them a limit never actually taken and a tolerance ten times too loose.

gvr.limits 0.5.2 fixes the first three, and Studies 7 to 9 reproduce unchanged. The two audits together found fourteen errors that the author's own discipline had missed.

### Sensitivity to the arbitrary settings

The extreme value (10⁻⁷), tolerance (10⁻³), number of draws (5) and random seed were chosen once. Studies 7 and 8 were re-run with each one varied in turn: the extreme from 10⁻⁵ to 10⁻⁹, the tolerance from 10⁻² to 10⁻⁴, from 3 to 10 draws, and four other seeds.

| Quantity | Default | Range across all variants |
| --- | --- | --- |
| Study 7: hand-chosen limits, of 300 | 184 | 184 in every variant |
| Study 7: every parameter to zero, of 300 | 294 | 292–296 |
| Study 7: false alarms, of 725 | 0 | 0 in every variant |
| Study 8: Opus's answers, of 370 | 361 | 349–363 |
| Study 8: real errors caught, of 7 | 7 | 7 in every variant |
| Study 8: false alarms, of 725 | 18 | 6–42 |

Study 7's stated and zero-limit results and Study 8's detection hold in every variant (the runs did not recompute Study 7's random comparison, Haiku's checks or Study 9). Study 8's false alarms do not: at an extreme of 10⁻⁵ they reach 42 (5.8 %), which would fail H2's 5 % threshold, and at 10⁻⁹ they fall to 6. That is slow convergence again. H2's support holds only at the pre-registered setting, so the paper's claim about false alarms is weaker than its claim about detection.

The audit added two caveats about Study 8. First, the equal detection counts of Studies 7 and 8 (361 each) partly reflect chance: the two disagree on four borderline errors, two in each direction. Second, 16 of Opus's flags come from planted errors that are undefined at the extreme, which any checker answer would flag.

### Property-based tests of the released checker

The toolkit's limit checker was tested against ten properties that must hold for every input, on thousands of random formulas (sums of power laws over two to five parameters with random ranges):

- A correct answer, or any rewrite of it, always passes.
- A common scale factor never changes a verdict.
- A constant-factor error beyond the tolerance fails every limit that is checked, and one within it passes.
- Dropping an independent term is always caught at that term's zero limit.
- An unknown limit is never counted as passed, and every limit lands in exactly one outcome.
- No evaluation breaks the constraint.
- Undefined, infinite or crashing answers fail, and every draw is evaluated.

A stress run of 20,000 formulas found no failure. To check that the tests can fail, realistic bugs were planted in the checker one at a time. The author's first six were too easy: the suite caught five, and the sixth led to a property counting draws. The second audit then showed six harder kinds of bug that all passed. With ten targeted tests added, each of 14 planted bugs now fails the suite. Planted bugs only test the tests if someone other than the test's author chooses them.

## 15. Limitations

All the studies use small, well-understood domains. Studies 1 and 2 establish which error classes defeat which checks; Studies 3 to 6 show that on closed-form derivations, standard numerical functions and problems composed from textbook parts, current models make few errors, most of them global.

- **Too few real errors.** Eight wrong answers and functions in 1,022 cannot test the detection hypotheses. Study 6's problems were new but assembled from known parts; larger programs, multi-step derivations and problems that need a new idea remain untested.
- **Small classes.** 34, 25 and 40 claims, from mechanics, elementary functions and textbook physics. Code with branches, loops or state, and multi-step derivations, are not covered.
- **Worked examples are a source of truth.** Their Study 1 score rests on having correct values to hand. For a genuinely new result there are none, and the realistic oracle then has units and data.
- **Some passes hold by construction.** In S3 the checks derived from the ideal model pass every ideal claim by definition; what S3 measures is how often idealisation is an error at 1 %, and whether noisy data catches it.
- **Simulations share idealisations.** Study 1's data check integrates the same idealised equations the formulas come from, so it cannot see modelling errors; Study 2's richer simulations are still models, not measurements.
- **Symbolic is not proof.** The symbolic checks are computer-algebra simplifications, which can fail to decide an identity and are not formally verified.
- **One pre-registered statistic was ill-posed.** H4's ratio has a ceiling below its threshold whenever miss rates are high; the phi correlation that replaced it was chosen after the run.
- **The optimisation is post hoc.** Costs are this harness's timings, equal weight across error classes is a choice, and the portfolio search was scored on the same data it was chosen from.
- **A sampled ground truth has blind spots.** Study 5's ground truth never came near an interior zero that a model found; isolated points escape random sampling, in references as in checks.
- **Mechanical limits need known answers.** Study 8 had a model supply them, so its results describe a model checker, not a person. 42 % of its answers restated the full answer, and the checks are numerical, so slowly converging limits raise false alarms. The planted errors were of one type only.
- **One author built the corpora, the errors and the checks**, with an AI assistant. The checking code itself had errors twenty-three times, caught and fixed as Sections 6, 7, 9, 12 and 14 report; one was found by reading a model's code, and fourteen by two independent audits.

## 16. Related work

The independence condition is the oldest idea here. N-version programming built several independent implementations of one specification and voted on their outputs \[1\]; Knight and Leveson then showed experimentally that independently written versions fail together far more often than independence predicts \[2\]. The shared-misconception case in this paper is the same effect, extended from implementations to claims, code and tests.

The individual checks are established techniques. Differential testing compares an implementation with an independent one \[3\]. Property-based testing evaluates claims at random inputs \[4\], and for polynomial identities random evaluation carries a probabilistic guarantee \[5, 6\]. Dimensional analysis goes back to Buckingham \[7\]. Metamorphic testing checks relations a correct answer must satisfy without a reference \[8\]. Interactive theorem provers such as Lean make the symbolic check a proof \[9\]. Mutation testing, used here to generate errors, measures how well a test suite distinguishes a program from its variants \[10\].

The framing comes from GVR \[11\], where verification is the binding constraint on automated improvement, oracles weaken along a gradient from exact reference to no ground truth, and consensus detects disagreement rather than truth. This paper's contribution is to fuse checks across code, mathematics and physics, to state when that fusion helps, and to measure it.

## 17. Conclusion

A fused oracle works, and the studies show where its value lies. Against random errors, stacking checks does nothing: one independent check that holds correct values catches them all. Against structured errors, cheap checks caught 11 %, because they share the error's assumption. Approximations pass checks made inside the regime where the approximation holds. Identities pass checks that assume positive values. Idealised formulas pass checks built from the same ideal model. Adding one check with a different source of truth lifted detection to 96 %. The errors real models made on closed-form derivations were of the first kind: rare (1 % overall, none from Sonnet or Opus), wrong everywhere, and caught by a single worked example. Numerical code was more careful still, with 1 wrong function in 290; that one was of the second kind, right on ordinary inputs and caught only by checks that reached the regime where it failed. Problems generated so their answers could not be recalled changed nothing: 2 wrong in 216, both wrong everywhere, and both passed by a limit check whose chosen limits removed the very term the model had dropped. Study 7 showed this was no accident: hand-chosen limits remove the part a problem adds, which is where its errors live. Study 8 showed the fix needs no reference: a model can supply the reduced answers, and then the false alarms come from slow convergence, not from wrong physics. Study 9 showed on fresh data that a second, more extreme check removes most of those for power laws, at a small cost, and that a logarithm's known answer must include its constant.

The design rule is therefore about sources, not counts. Checks that share a source missed almost exactly the same errors (phi 0.72 to 1.00), so several of them count as one. A fused oracle should draw each check from a different source (algebra, random evaluation over the full domain, dimensional structure, an independent implementation, measured data), test away from round example values and into every regime the specification names, and report with every verdict where each passing check came from. Limit checks should take every parameter to zero, not the few limits that come to mind: on planted dropped terms, limits chosen by hand caught 61 % and every parameter to zero 98 %. The oracle should order its checks by cost and by catch rates fitted to data, since the checks are not independent, and where no reference exists it should vote by majority across independent generations rather than flag any disagreement. Its ground truth deserves the same suspicion as its checks: in Study 5 a model found a case the study had missed. So does its code: two independent audits found fourteen errors that the author's own checks had missed. The open question is where real errors live. On closed-form problems, standard numerical functions and new compositions of known parts, current models rarely err; the next studies should look at larger programs and derivations that need a genuinely new idea, where neither the model nor the checker has seen the answer before.

## References

1. A. Avizienis. The N-Version Approach to Fault-Tolerant Software. *IEEE Transactions on Software Engineering*, 1985.
2. J. C. Knight, N. G. Leveson. An Experimental Evaluation of the Assumption of Independence in Multiversion Programming. *IEEE Transactions on Software Engineering*, 1986.
3. W. M. McKeeman. Differential Testing for Software. *Digital Technical Journal*, 1998.
4. K. Claessen, J. Hughes. QuickCheck: A Lightweight Tool for Random Testing of Haskell Programs. *ICFP*, 2000.
5. J. T. Schwartz. Fast Probabilistic Algorithms for Verification of Polynomial Identities. *Journal of the ACM*, 1980.
6. R. Zippel. Probabilistic Algorithms for Sparse Polynomials. *EUROSAM*, 1979.
7. E. Buckingham. On Physically Similar Systems: Illustrations of the Use of Dimensional Equations. *Physical Review*, 1914.
8. T. Y. Chen et al. Metamorphic Testing: A Review of Challenges and Opportunities. *ACM Computing Surveys*, 2018.
9. L. de Moura, S. Ullrich. The Lean 4 Theorem Prover and Programming Language. *CADE*, 2021.
10. R. DeMillo, R. Lipton, F. Sayward. Hints on Test Data Selection: Help for the Practicing Programmer. *IEEE Computer*, 1978.
11. B. Goodwin. One Quotient, Two Maps: Generation and Verification Over an Equivalence Structure, and the Oracle Gradient as Separability. 2026. [github.com/bentgood2-cmd/gvr-toolkit](https://github.com/bentgood2-cmd/gvr-toolkit)
12. L. G. Mitten. An Analytic Solution to the Least Cost Testing Sequence Problem. *Journal of Industrial Engineering*, 1960.
13. R. W. Butterworth. Some Reliability Fault-Testing Models. *Operations Research*, 1972.
