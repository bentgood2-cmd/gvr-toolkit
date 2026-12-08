# The Quotient: one structure behind generation and verification

Everything in this codebase is one control loop — *generate* a candidate, *verify* it
against an oracle, *repair* on the feedback — and the loop has a single underlying
object: an **equivalence relation on the candidate space**. Both halves of the loop are
maps out of the resulting quotient. This section states that frame; the rest of the
report is its instances, and [FINDINGS](FINDINGS.md) §8 closes the loop back onto it.

Let `X` be the candidate space (programs, orbits, model fits, Turing machines, set
partitions) and `~` an equivalence on it — very often the orbits of a symmetry group
acting on `X`. Write `X/~` for the quotient.

**Generation is a section.** A generator that emits every element of `X` and discards
redundancy pays `|X|`; one that emits a single representative per class — a *section* of
the quotient map — pays only `|X/~|`. That class count is a hard floor: no correct
enumerator that respects `~` can emit fewer distinct objects. Choosing a **canonical
form** is choosing a section.

**Verification is a labeling by invariants.** A verifier is a family of functions the
answer must satisfy; the useful ones are **class invariants** — constant on each class,
i.e. they factor through `X/~`. Three tiers, by how much they pin:

- **Reference** — the invariant *is* the class label (differential testing against a
  trusted reference). The only tier that pins an answer.
- **Metamorphic** — a nontrivial invariant the answer must obey (round-trip identity,
  conservation law, invariance under an irrelevant transformation). **Necessary, not
  sufficient**: constant on classes does not mean it *separates* them.
- **Consensus** — several invariants must agree. Detects disagreement, not truth: if the
  true value lies outside every verifier's range, they can all agree and all be wrong.

**Verifier strength is a separation.** The invariants a verifier carries induce their own
quotient (points it cannot tell apart); the verifier is as strong as that quotient is
*fine* relative to the quotient induced by truth. The **coverage gate** measures this
directly: a surviving mutant is two points the verifier merged that truth separates. The
generator's floor and the verifier's strength are the **same measurement at opposite
ends** — one counts the classes that must be covered, the other the classes that can be
distinguished.

## The oracle gradient is separability

Ordering domains by how finely their *computable* invariants separate the truth quotient
reproduces the oracle gradient, now with a precise meaning at each step. Code and physics
have a reference (an exact label); epidemiology's invariants merge genuinely distinct
parameters; ethics has no truth label at all, only consistency; and busy beaver is the
limit — the truth quotient is well-defined but no computable invariant separates it, and
for an explicit known machine the separation is independent of ZFC.

## Six instances of one structure

| Domain | Equivalence `~` | Generation floor | Strongest invariant | Separates truth? |
|---|---|---|---|---|
| Multiset partitions | equal-element swaps | `p(n)` (all-equal) up to Bell(n) | canonical form = exact label | yes — exact enumeration |
| Code repair | behavioral equivalence | reachable edits (generator-bound) | trusted reference | yes — pins the class |
| Orbital mechanics | — (continuous params) | — | observations (reference) | yes; conservation laws do not |
| Epidemiology | fits with equal early residual | — | growth-rate / consensus | no — merges distinct R₀; truth outside class |
| Ethics | frameworks up to consistency | 6 candidates | anonymity / Pareto / transitivity | no label exists — rejects only |
| Busy beaver | state relabeling (S_n) + reachability | Burnside over partitions of n → ~10⁸ seeds | sound deciders (partial) | label exists, not computably separable |

Reading top to bottom traces the gradient from exact enumeration to formal unknowability.
The generation floor is studied directly in [CONTRIBUTION](CONTRIBUTION.md) (the Bell(n) →
`p(n)` collapse behind the more-itertools fix); the verification side is the four domains
in [BENCHMARKS](BENCHMARKS.md) and [FINDINGS](FINDINGS.md). What transfers across all six
is the structure — section, canonical form, representatives, class invariant — not any
numerical identity between domains.

## The verifier's quotient is an orbit structure (0.2.0)

Testing six consequences of the 2026 VP ≠ VNP results sharpened one line of this frame. The
quotient a verifier induces is the orbit partition of its **invariance group**: a verifier
pins an answer only up to the transformations it cannot see, and aggregation (sums, votes,
magnitudes) enlarges that group. The contrast the results suggested — "signed relations pin,
positive tallies don't" — was refuted: an unsigned sum of squares separates exactly as well as
per-point signed equality, while a *signed* sum is the weakest check of all, because
cancellation is how wrong candidates get through.

That reading turns three questions into instruments. *Which orbits did the verifier merge?*
— probe it with whole-candidate transformations (`probe_invariance`; it found the physics
conservation check blind to every tested rotation while the local gate passed). *Does the
generator's section reach the target class at all?* — for affine families, an exact rank
test proves it does not (`certify_affine`). *Which invariants in the spec actually cut the
quotient?* — ablate them one at a time (`ablate_relations`). Results: FINDINGS §9 and
`experiments/vpvnp/REPORT.md`.
