# Pre-registration — VP ≠ VNP → GVR claims

Written 2026-12-08 **before any experiment was run**. Hypotheses, metrics and the
add / don't-add rule for each claim are fixed here; results are reported against them
whatever they show. All randomness is seeded; every number in the report comes from
`results/*.json` produced by the scripts in this folder.

Common setup. Toolkit = `gvr-toolkit` 0.1.0 as shipped in `gvr-everything-2026-12-07`.
Verifier under test is the toolkit's own `ReferenceVerifier` unless stated.

---

## C1 — Verifier strength over higher-order mutants needs sampling (VNP-shaped sum)

**Claim.** Strength = fraction of mutants a verifier kills. Over k-th-order mutants
(k ≥ 2 simultaneous mutations) the mutant space grows as C(m,k); the claim is that the
exact rate is *not* cheaply predictable from first-order (FOM) results, so it must be
estimated by sampling.

**Cheap predictor P0 (coupling hypothesis).** A higher-order mutant (HOM) survives iff
every component FOM survives individually.

**Corpus.** ≥ 10 small pure functions with trusted references; AST mutation operators
(comparison swap, arithmetic swap, constant ±1, and/or swap). Exact enumeration of all
FOMs, all 2nd-order HOMs, and all 3rd-order HOMs where C(m,3) ≤ 20 000.

**Metrics.** True HOM survival rate s_k; P0's predicted rate; absolute and relative error;
*masking rate* = fraction of HOMs that survive although ≥ 1 component is killed;
P0 survivor recall = |true survivors ∩ predicted| / |true survivors|.

**Decision.** C1 SUPPORTED iff, for k = 2, relative error of P0 > 25 % on ≥ half the
functions **or** pooled survivor recall < 0.80. If supported → add `gvr/strength.py`
(sampled HOM strength with exact CI). If not → do not add; record that first-order
results suffice in practice.

## C2 — For counting questions, report a bound

**Claim.** A sampled estimate with an exact (Clopper–Pearson) interval is calibrated,
including the zero-hit regime where the point estimate says "0".

**Test.** For each function, k = 2 and 3, sample n ∈ {50, 200} HOMs with replacement,
1 000 repetitions, seed-fixed. Metric: empirical coverage of the 95 % two-sided CP
interval for the true s_k; frequency of zero-hit samples while s_k > 0.

**Decision.** Calibration holds iff pooled coverage ≥ 0.93. Added only as part of the
C1 module (no separate module).

## C3 — Signed relations pin; tallies don't (determinant vs permanent analogy)

**Competing hypotheses.**
A (the analogy as stated): verifiers built from signed relations accept fewer wrong
candidates than unsigned / tally verifiers.
B (alternative, registered now): what matters is the verifier's *invariance group*
(information it discards), not sign. Predictions under B: per-sample signed equality and
sum-of-squares accept identical sets; magnitude-only accepts the sign-flip orbit; a single
signed **aggregate** (Σ residuals = 0) is the *worst* — cancellation hides errors.

**Test.** Candidates = integer coefficient vectors c ∈ [−3,3]^d (d = 3, 4) for
f_c(x) = Σ c_j φ_j(x); truth c*; m ∈ {3, 5, 8} sample points; 50 seeds. Exact
enumeration of the accepted set for: V_eq (all r_i = 0), V_sq (Σ r_i² = 0), V_abs
(|f_c(x_i)| = |f*(x_i)| ∀i), V_vote (≥ ⌈m/2⌉ of per-point checks pass), V_sum (Σ r_i = 0).

**Decision.** If A's ordering holds → keep claim 3 as written in FINDINGS. If B's
predictions hold → claim 3 is **refuted as stated**; replace with the invariance rule.
Add `gvr/invariance.py` (structured-transform probe) only if it finds survivors that the
toolkit's existing local-mutation `gate` misses on ≥ 1 verifier in this test.

## C4 — Impossibility tier: certify that no reachable candidate can pass

**Method.** For an affine generator family {f0 + Σ a_j b_j} checked by an exact
reference on sample points X: if rank_Q[B | t − f0] > rank_Q[B] (exact rational
arithmetic), no candidate in the family passes. If B has full column rank, the unique
rational solution is also checked against the generator's integer box → complete
certificate for bounded integer generators.

**Test.** 400 random instances (half possible, half impossible by construction, the
impossible half split between out-of-span and in-span-but-outside-box). Metrics:
soundness (false certificates — must be 0), completeness on impossible instances,
wall time vs `repair()` exhausting the same generator.

**Decision.** Add `gvr/impossibility.py` iff soundness = 100 % and completeness ≥ 50 %.

## C5 — Gate the spec, not only the candidate

**Test.** 3 functions × planted spec defects: (i) vacuous relation (tautology),
(ii) weak sampler (inputs never reach a branch), (iii) relation weaker than intended,
(iv) wrong-but-strong reference, plus correct specs as controls. Methods: existing
candidate `gate`; spec gate = relation ablation (unique-kill count per relation) and
reference mutation.

**My registered prediction:** the spec gate adds no *detection* beyond the candidate gate,
may add *localization* (which relation is dead), and neither catches (iv).

**Decision.** Add `gvr/spec_gate.py` iff it detects or localizes ≥ 1 defect class the
candidate gate cannot, with no false alarms on correct specs.

## C6 — A proven floor is not a cost

Not empirically testable (asymptotic bounds with unspecified constants). Documentation
note only; no code.
