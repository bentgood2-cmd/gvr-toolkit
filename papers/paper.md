# One Quotient, Two Maps: Generation and Verification Over an Equivalence Structure, and the Oracle Gradient as Separability

**Brett Goodwin**
*U-AIS Research Group*
<!-- edit author/affiliation as needed -->

**Abstract.** Automated-improvement systems share one loop: *generate* a candidate, *verify* it against an oracle, *repair* using the feedback. We give this loop a single underlying object — an equivalence relation on the candidate space — and show that both of its halves are maps out of the resulting quotient. Generation is a *section*: it picks one representative per class, so the number of classes is a hard floor on how much it must emit. Verification is a *labeling by invariants*: a function that is constant on classes. This identification is exact, not metaphorical — a metamorphic oracle is a class invariant (an equivariance in general, strictly constant on classes in the invariance case our examples use), a reference oracle *is* the class label itself, and a verifier's strength is the fineness of the quotient its invariants induce, measured against the quotient induced by truth. Under this lens the two combinatorial floors we measure (Bell(*n*) positional partitions collapsing to *p*(*n*) distinct ones; the astronomical table-count of Turing machines collapsing under state-relabeling symmetry, whose conjugacy classes are exactly the integer partitions of the state count) and the four-domain *oracle gradient* (code, orbital mechanics, epidemiology, ethics) become one picture: the generator quotients the candidate space to representatives; the verifier quotients it to invariants; and the oracle gradient is the degree to which *computable* invariants separate the truth quotient. Its limit is busy beaver, where the truth quotient is well-defined, no computable invariant separates it, and for an explicit, known machine the separation is not even settled by the standard axioms of mathematics (it is independent of ZFC). We report measured results, negative and limiting results, a table casting six domains as instances of one structure, and the methodological finding that the framework caught ten errors in its own verifiers — each an invariant that was not, in fact, constant on classes. Finally, we test six consequences suggested by the 2026 proofs that VP ≠ VNP against pre-registered rules: one is refuted and replaced by a sharper statement (a verifier pins an answer only up to its invariance group, and aggregation adds invariances), and three yield new verifier instruments — an invariance probe, exact impossibility certificates for affine generators, and spec relation ablation.

## 1. Introduction

A single control loop underlies automated program repair, formal theorem proving, reinforcement learning against a simulator, and iterative scientific model fitting: a *generator* proposes a candidate, a *verifier* (an oracle) judges it, and the judgment drives *repair*. The loop converts a hard synthesis problem into an easier checking problem — provided the check is sound.

An earlier version of this work made two claims: the **generator sets the ceiling** (which solutions are reachable) while the **verifier sets the floor of trust** (which claims are believable); and the *availability* of verification degrades across domains in a fixed pattern, the **oracle gradient**, as the domain's oracle weakens from a complete reference to nothing at all. Both claims survive here, but they turn out to be two readings of one structure.

That structure is an **equivalence relation on the candidate space**, and the contribution of this paper is to show that generation and verification are both maps out of its quotient:

- **Generation is a section** — one representative per equivalence class. The number of classes is therefore a *floor* on the generator's output, and enumerating representatives directly (rather than generating redundant objects and filtering) is exactly the move that pays that floor instead of the ceiling.
- **Verification is a labeling by invariants** — functions constant on classes. A metamorphic oracle is such an invariant — strictly so for invariance-type relations, an equivariance in general; a reference oracle is the class label itself; and the strongest tier a domain admits is the finest the invariants can separate the quotient.

The reward for the identification is that the combinatorial floor we exploit in one place and the oracle gradient we chart in another stop being two results and become one: the same quotient, read on the generator side as *how few things are genuinely distinct*, and on the verifier side as *how finely truth can be told apart by the invariants available*. The oracle gradient is then precisely the **separability of the truth quotient by computable invariants**, and its limit — where that separation provably fails — is the busy-beaver function.

## 2. The quotient

Let *X* be the candidate space (programs, orbits, model fits, Turing machines, set partitions). Let ~ be an equivalence relation on *X* — very often the orbits of a group *G* acting on *X* — and write *X*/~ for the quotient. Two maps out of the quotient organize everything that follows.

**Generation = a section.** A generator that emits every element of *X* and discards redundancy pays |*X*|; a generator that emits one representative per class — a *section* *X*/~ → *X* — pays only |*X*/~|. That class count is a hard floor: no correct enumerator that respects ~ can emit fewer distinct objects. Choosing a *canonical form* is choosing a section.

**Verification = a labeling by invariants.** A verifier is a family of functions *v* : *X* → *V* that the correct answer must satisfy. The useful ones are **class invariants**: *v* is constant on each class of ~, i.e. *v* factors through *X*/~. Three tiers, by how much they pin:

- **Reference (differential).** *v* *is* the class label: it assigns each class its true value. This is the only tier that pins an answer, and it exists only where a trusted reference does.
- **Metamorphic.** *v* is a nontrivial invariant the answer must obey — a round-trip identity, a conservation law, invariance under an irrelevant transformation. These need no reference, but they are **necessary, not sufficient**: an invariant constant on classes need not *separate* them, so several incompatible candidates can satisfy every relation. (A pure invariance *f*(*Tx*) = *f*(*x*) is constant on the orbits of *T*; a general metamorphic relation *f*(*Tx*) = *g*(*f*(*x*)) is an equivariance — it factors through the quotient without being constant on it. The worked examples here are the invariance type.) Metamorphic checks only *reject*.
- **Consensus.** Several invariants must agree. Agreement signals robustness; but consensus **detects disagreement, not truth** — if the true value lies outside the range of every *v*, they can all agree and all be wrong.

**Verifier strength is a separation.** The invariants a verifier carries induce their own quotient *X*/≈ᵥ (points its checks cannot tell apart). The verifier is as strong as that quotient is *fine* relative to the truth quotient *X*/≈ₜᵣᵤₜₕ. A **coverage gate** measures this directly by mutation testing: perturb an accepted candidate; any mutant the verifier still accepts is two points it has merged that truth separates — a coarseness in ≈ᵥ. A surviving mutant may instead be an *equivalent mutant* (same truth-class, correctly merged); deciding which is deciding membership in ≈ₜᵣᵤₜₕ, undecidable in general, so the gate is a review aid, never a silent accept. The generator's floor and the verifier's strength are thus **the same measurement at opposite ends**: one counts the classes that must be covered, the other counts the classes that can be distinguished.

## 3. The generation side: the floor is the class count

{FIG1}

Two instances show the floor concretely, and the second is where the intuition that "the two sides are the same object" is confirmed rather than asserted.

**Multiset partitions.** The `set_partitions` routine of a widely used library enumerates partitions *positionally*: on an *n*-element input it emits Bell(*n*) objects. When elements repeat, the genuinely distinct partitions are far fewer — for *n* identical elements, exactly the integer-partition count *p*(*n*). Here *X* is the positional partitions, ~ identifies partitions equal up to swapping equal elements (a symmetric-group action on the equal elements), and the floor |*X*/~| runs from Bell(*n*) down to *p*(*n*) in the all-equal case. The contribution is a section — a canonical form (blocks in non-increasing lexicographic order, each produced once) — enumerated directly, so cost tracks the floor, not the ceiling: a speedup exceeding four orders of magnitude on adversarial inputs, verified byte-identical to the filter-based output on every tested configuration and shipped as a non-breaking opt-in.

**Busy beaver.** Computing BB(*n*) — the most steps an *n*-state, 2-symbol Turing machine runs before halting — requires classifying each *n*-state machine as halting or not. The generator is finite: there are on the order of (4*n*+4)^(2*n*) transition tables. But the relevant ~ is machine equivalence under *state relabeling* (the symmetric group *S*ₙ acting on the state names) together with unreachable-state pruning, and reducing the table count by that symmetry is a Burnside/Pólya sum whose terms are indexed by the **conjugacy classes of *S*ₙ** — which are exactly the **integer partitions of *n***. The partition function that is the *floor* in the multiset problem reappears here as the *index set of the symmetry reduction* of the busy-beaver generator. The modern BB(5) enumeration carries this further, to a canonical *tree normal form* that prunes by reachability and leaves on the order of 10⁸ machines actually to verify — the same ceiling→floor collapse, one layer deeper.

The honest caveat keeps the claim precise: *p*(*n*) indexes the *group-theoretic* reduction (the Burnside sum over cycle types), not the exact machine count after reachability pruning. The partition function lives in the *machinery* of the collapse, not as the floor's value. What transfers exactly is the structure — section, canonical form, representatives — not a numerical identity between *p*(*n*) and anything in busy beaver.

{FIG2}

## 4. The verification side: the oracle gradient is separability

On the verifier side the same quotient is read as a question of *separation*: how finely do the computable invariants a domain admits cut the truth quotient? Ordering domains by that answer reproduces the oracle gradient, now with a precise meaning for each step (Figure 2b; Table 2).

### 4.1 Code repair — invariant separates completely

With a trusted reference, the invariant *is* the class label: differential testing assigns each candidate its true behavioral class, so the loop *finds* the fix. On a standard benchmark a blind single-edit mutation generator repaired about 22% of defects while a strong generative model reached 100% — the generator sets the ceiling, because the mutator could not *express* non-single-token fixes. The coverage gate, applied to accepted fixes, repeatedly flagged survivors that triage then proved to be equivalent mutants: points correctly merged by ≈ₜᵣᵤₜₕ.

### 4.2 Orbital mechanics — reference separates; conservation does not

Recovering a two-body orbit's parameters from noisy positions, the reference tier (the observations) separates completely: recovery is exact at zero noise and degrades linearly, at about 0.24× the observation noise (Figure 3a). The metamorphic tier (energy, angular momentum) is constant on classes but does *not* separate them — a rotated orbit has identical energy and angular momentum yet a trajectory RMSE of 1.36, and an orbit integrated with the *wrong* gravitational constant still conserves its own energy. Consensus flags an energy-gaining integrator, yet a symplectic integrator conserves energy to ~10⁻⁴ while accumulating visible trajectory error: a conserved invariant is not a separating one.

### 4.3 Epidemiological forecasting — invariants too coarse, and the truth outside them

Here the invariants are structurally too coarse and the loop can only *bound*. Two failures are intrinsic. **Practical unidentifiability**: from early-growth data the basic reproduction number ranges from 1.65 to 3.14 across fits whose residuals all sit below any realistic noise floor, because early growth fixes the growth rate, not the parameters separately — the invariant merges truth-classes that are genuinely distinct, *even at zero noise*. **Misspecification**: when the true process lies outside every candidate model (time-varying transmission), a simple and a richer model both fit the early window essentially perfectly yet forecast a peak 8–10× too high and weeks late — *and they agree* (Figure 3b). The truth-class is not in the range of any *v*, so consensus certifies a wrong answer.

### 4.4 Distributive ethics — invariants with no truth-valued label

With no moral ground truth the reference tier is gone: there is no map from classes to true values. What remains are pure consistency invariants — anonymity (relabeling individuals), the Pareto relation, transitivity — and they have teeth, rejecting three of six candidate frameworks outright (Figure 3c), including a majority-rule aggregator with an intransitive Condorcet cycle. But passing is necessary, not sufficient: three mutually incompatible frameworks survive, consensus is unanimous on dominance and split on equity trade-offs, and optimizing one framework to its limit produces outcomes another coherent framework rates worst (a Goodhart failure). The loop can eliminate the incoherent and map the genuine disagreements, then it must stop.

{FIG3}

### 4.5 Busy beaver — the truth quotient exists but no computable invariant separates it

The limit of the gradient. The truth quotient is perfectly well-defined (each machine halts or does not), so unlike ethics there *is* a label — but no computable family of invariants separates it, because separation is the halting problem. The practical BB(5) proof is exactly this loop run on the verifier side: each *decider* is a sound invariant that certifies non-halting for one structural class (cyclers, translated cyclers, backward reasoning, closed-tape reductions) and abstains elsewhere — necessary-not-sufficient class invariants, stacked; the **holdouts** are survivors; writing a new decider to clear them is *repair of the verifier*; and trust bottoms out in a machine-checked proof. Two things make it the asymptote. There is nothing to repair on the artifact side — the machines are not buggy, so the loop exercises only verifier-strengthening. And the separation provably cannot be completed: there is an explicit Turing machine — 7910 states as first constructed [15], since reduced to well under a thousand in later work — whose halting is independent of ZFC, so no consistent, recursively axiomatized theory extending ZFC labels every class. The oracle is not merely absent or expensive; it is formally nonexistent.

## 5. The verifier is the hard part

Across development the framework caught **ten distinct errors in its own verifiers** (seven during the original work, three in the study of §7) before any corrupted a reported result (Table 1). In the quotient language each was an invariant that was *not* constant on the truth-classes it claimed to respect, or a probe exposing a separation the verifier only appeared to make. Each was surfaced by a cheap falsification probe — usually a known-answer or zero-noise check a correct verifier must survive. The discipline is the paper's methodological core: because a weak verifier manufactures false confidence, the reflex that protects the work is to *doubt the instrument before the result* whenever an outcome is suspiciously clean or alarming.

| # | Domain | Verifier error | False result it produced |
|---|--------|----------------|--------------------------|
| 1 | code (scaling) | input never exercised the slow path | a real O(*n*²) bug would pass |
| 2 | code (race) | the critical section was accidentally atomic | a real race would pass |
| 3 | code (perf) | the "slow" step was a fast C memmove | wrong optimization target |
| 4 | code (benchmark) | one test run, not the full suite | reported 5/5; truth was 3/5 |
| 5 | code (gate) | crashes counted as mutation kills | spurious perfect score |
| 6 | physics (fit) | single-start optimizer in a bad basin | "3.16 error" at zero noise |
| 7 | ethics (check) | sorting a partial order (`frozenset`) | equal sets compared unequal |
| 8 | §7 spec ablation | crashes credited to whichever relation ran the candidate | a tautology appeared to do work |
| 9 | §7 certificate test | every rank-deficient test case happened to be solvable | completeness 100 %; truth 75 % |
| 10 | §7 invariance probe | transforms that raised were silently skipped | zero blind spots reported; truth eleven |

*Table 1. Verifier errors caught during development, each by a falsification probe rather than by inspection.*

## 6. Six instances of one structure

Table 2 is the payload of the merge: each domain named by its quotient, its generation floor, the strongest invariant it admits, and whether that invariant separates the truth quotient.

| Domain | Equivalence ~ | Generation floor | Strongest invariant | Separates truth? |
|---|---|---|---|---|
| Multiset partitions | equal-element swaps (*S* on equal elts) | *p*(*n*) (all-equal) up to Bell(*n*) | canonical form = exact label | yes — exact enumeration |
| Code repair | behavioral equivalence | reachable edits (generator-bound) | trusted reference | yes — pins the class |
| Orbital mechanics | — (continuous params) | — | observations (reference) | yes; conservation laws do not |
| Epidemiology | fits with equal early residual | — | growth-rate / consensus | no — merges distinct *R*₀; truth outside class |
| Ethics | frameworks up to consistency | 6 candidates | anonymity / Pareto / transitivity | no label exists — rejects only |
| Busy beaver | state relabeling *S*ₙ (+ reachability) | Burnside over partitions of *n* → ~10⁸ seeds | sound deciders (partial) | label exists, not computably separable |

*Table 2. One equivalence structure across six domains. The generator reads it as a floor on distinct objects; the verifier reads it as separation of the truth quotient by available invariants. Reading top to bottom traces the oracle gradient from exact enumeration to formal unknowability.*

## 7. A test of the frame: what VP ≠ VNP suggests, checked

In November 2026 two independent proofs that VP ≠ VNP were posted with Lean formalizations [17, 18]. In this paper's terms the result is a proven case of a cheap verifier that does not yield a cheap generator: a VNP polynomial is a cheap check summed over every candidate [16], and the permanent — the unsigned twin of the determinant — has no polynomial-size algebraic circuit (outside characteristic 2, where the two coincide). The reported technique is itself verifier-side: a variant of Strassen's asymptotic spectrum [19] splits the problem into two cases, one closed by a rank invariant and the other by diagonalization. That suggested six consequences for the loop. Each was turned into a test with its hypothesis, metric and add/don't-add rule fixed before any run; all code, rules and raw results ship with the toolkit (`experiments/vpvnp/`).

{FIG4}

**Strength is a sample, so report a bound.** Over higher-order mutants the class count grows as C(*m*, *k*). Enumerating every second- and third-order mutant of twelve functions, the first-order predictor ("a combination survives iff its parts do") recovered only 55 % of true survivors (95 % CI 35–73 %), always erring toward a verifier that looks stronger than it is [20]. But seven of the ten misses were equivalent rewrites — two edits composing to a correct program, i.e. points correctly merged by ≈ₜᵣᵤₜₕ — and no gate decision changed for a real reason. The durable part is the reporting rule: exact binomial intervals [21] were calibrated (coverage 0.987), and at fifty samples up to 77 % of runs saw no survivor while survivors existed, where a point estimate would read "100 %".

**Sign is not the variable; the invariance group is.** The determinant/permanent contrast suggested that signed relations pin answers and positive tallies do not. Exhaustive enumeration refuted this as stated (Figure 4a): an unsigned sum of squares accepted exactly the same set as per-point signed equality, and a *signed* aggregate (Σ residuals = 0) was the weakest verifier, because cancellation is precisely what lets wrong candidates through. The correct statement is the quotient's own: *a verifier pins an answer only up to its invariance group*, ≈ᵥ is the orbit partition of that group, and aggregation (sums, votes, magnitudes) enlarges the group. A probe that applies whole-candidate transformations rather than local edits found, on the orbital-mechanics domain, that the conservation check is blind to all eleven tested rotations while the local mutation gate reported every mutant killed — rediscovering §4.2's rotated-orbit limit mechanically.

**A generator-side separating invariant: impossibility.** When the generator's family is affine in its parameters, an exact rational rank test proves that the section's image misses the target class entirely. Against brute force over 600 instances it issued no false certificate and certified 75 % of impossible instances (Figure 4b); every miss was the one predicted blind spot (rank-deficient basis, target in span), returned as undetermined, never as possible. This turns "budget exhausted" into "no fix exists in this family".

**Gate the specification.** Running each metamorphic relation alone against the mutant pool localized three of three planted vacuous relations and flagged three of three weak samplers, where the candidate gate caught one of three of each (Figure 4c); my pre-registered prediction that it would add nothing was wrong. It is weaker than the candidate gate on weakened properties, so the two are complementary, and neither detects a specification that precisely encodes the wrong intent — the residue that bottoms out on a human.

**A floor is a guarantee, not a cost.** The proven lower bound for the permanent is quasi-polynomial against a roughly 2ⁿ upper bound; a proven floor certifies the least work any method needs and says nothing about what the best method costs. Nothing in the result transfers to Boolean search, and the frame claims none.

## 8. Discussion

The merged view sharpens, it does not enlarge. It *explains* three things that were separate observations: metamorphic testing is class-invariant construction; the enumeration floor and the coverage gate are the same count taken from the generator and verifier ends; and the oracle gradient is the separability of the truth quotient by computable invariants, with a clean place for each domain. It yields a design rule unchanged in force but clearer in origin: **an improvement system's honest output is dictated by how finely its invariants separate truth.** Complete separation licenses a point answer with a proof-like guarantee; partial separation licenses an interval plus an explicit misspecification flag, and a confident point estimate is then the dangerous failure; no separating label licenses only rejecting incoherence and mapping disagreement, after which the system must stop.

What the merge does **not** buy is power. It computes nothing that was not computable before. The equivalent-mutant problem is just "is this pair in ≈ₜᵣᵤₜₕ," which stays undecidable; busy beaver stays uncomputable; the ethics residue stays a human's to resolve. Underlying all of it is one limit the quotient makes exact: verification never produces truth from nothing — every invariant grounds on a trusted reference, a mathematical axiom, or a human, and the residue no internal check resolves does not shrink as machinery is added. It is exposed.

## 9. Related work

Automated program repair and its overfitting pathology are long studied [1, 2]; the coverage gate is mutation testing [3, 4] repurposed as a measure of invariant strength. The metamorphic tier formalizes metamorphic testing [5], here recast as class-invariant construction. Practical unidentifiability via flat profile likelihoods is standard in systems biology [6], and the growth-rate/reproduction-number degeneracy and SIR-vs-SEIR misspecification are classical in epidemiology [7, 8]. The ethics instantiation rests on social-choice impossibility [9] and Goodhart's law [10]. Enumeration up to a symmetry group via Burnside/Pólya counting, with conjugacy classes of *S*ₙ indexed by integer partitions, is classical combinatorics [11]; direct multiset-partition generation descends from Knuth's treatment [12]. The busy-beaver function is due to Radó [13]; the determination of BB(5) by cooperative deciders and its machine-checked proof is recent [14]; and the existence of an explicit Turing machine whose behavior is independent of ZFC is due to Aaronson and Yedidia [15].

## 10. Conclusion

Generate–verify–repair is one machine built over one quotient. The generator picks representatives — and the fewer genuinely distinct classes there are, the less it must emit. The verifier labels classes by invariants — and the more finely those invariants separate truth, the more the loop can claim. The two are the same structure read from opposite ends, and the oracle gradient is just how far the computable invariants of a domain get toward separating a truth quotient that, at the far end, exists but cannot be separated at all. Tested against the VP ≠ VNP results, the frame lost one claim and gained a sharper one: what a verifier cannot tell apart is exactly the orbit structure of its invariance group, and that structure can be probed, certified and ablated. The framework's value is not that it always succeeds but that it fails *legibly*, that it names which classes it cannot tell apart, and that it is built to catch its own verifier before it catches anything else. The honest maximum of verification is to narrow what could be true and to state plainly how much narrowing was actually done.

## References


[1] C. Le Goues, T. Nguyen, S. Forrest, W. Weimer. *GenProg: A Generic Method for Automatic Software Repair.* IEEE TSE, 2012.

[2] E. Smith, E. Barr, C. Le Goues, Y. Brun. *Is the Cure Worse than the Disease? Overfitting in Automated Program Repair.* ESEC/FSE, 2015.

[3] R. DeMillo, R. Lipton, F. Sayward. *Hints on Test Data Selection.* IEEE Computer, 1978.

[4] Y. Jia, M. Harman. *An Analysis and Survey of the Development of Mutation Testing.* IEEE TSE, 2011.

[5] T. Y. Chen et al. *Metamorphic Testing: A Review of Challenges and Opportunities.* ACM Computing Surveys, 2018.

[6] A. Raue et al. *Structural and Practical Identifiability Analysis via Profile Likelihood.* Bioinformatics, 2009.

[7] J. Wallinga, M. Lipsitch. *How Generation Intervals Shape the Relationship Between Growth Rates and Reproductive Numbers.* Proc. R. Soc. B, 2007.

[8] H. Wearing, P. Rohani, M. Keeling. *Appropriate Models for the Management of Infectious Diseases.* PLoS Medicine, 2005.

[9] K. Arrow. *Social Choice and Individual Values.* Wiley, 1951.

[10] D. Manheim, S. Garrabrant. *Categorizing Variants of Goodhart's Law.* arXiv:1803.04585, 2018.

[11] F. Harary, E. Palmer. *Graphical Enumeration.* Academic Press, 1973.

[12] D. E. Knuth. *The Art of Computer Programming, Vol. 4A: Combinatorial Algorithms, Part 1.* Addison-Wesley, 2011.

[13] T. Radó. *On Non-Computable Functions.* Bell System Technical Journal, 1962.

[14] bbchallenge Collaboration. *Determination of the fifth Busy Beaver value* (BB(5) = 47,176,870), with a Coq-verified proof, 2024.

[15] S. Aaronson, A. Yedidia. *A Relatively Small Turing Machine Whose Behavior Is Independent of Set Theory.* 2016.

[16] L. G. Valiant. *Completeness Classes in Algebra.* STOC, 1979.

[17] Anthropic. *VP ≠ VNP over every field* (paper and Lean formalization). github.com/anthropics/formal-math, vp-vnp, 23 November 2026.

[18] OpenAI. *VP and VNP are different* (November 23 edition). github.com/openai/math, preprints, 23 November 2026.

[19] V. Strassen. *The Asymptotic Spectrum of Tensors.* J. reine angew. Math. 384, 1988.

[20] A. J. Offutt. *Investigations of the Software Testing Coupling Effect.* ACM TOSEM, 1992.

[21] C. J. Clopper, E. S. Pearson. *The Use of Confidence or Fiducial Limits Illustrated in the Case of the Binomial.* Biometrika, 1934.
