# VP ≠ VNP → GVR: six claims, tested

Sole author: Brett Goodwin · U-AIS Research Group · 2026-12-08

The VP ≠ VNP results announced 23 Nov 2026 suggested six claims about the
generate → verify → repair architecture. Each was turned into a falsifiable test, with
hypotheses, metrics and an add / don't-add rule written down **before** any run
(`PREREG.md`). This file reports every outcome against that registration, including the
claim that failed and the prediction of mine that turned out wrong.

Reproduce: `python c1c2_strength.py && python c1_triage.py && python c3_signed.py &&
python c4_impossible.py && python c5_specgate.py && python validate_modules.py`
(all seeded; numbers below are from `results/*.json`). `validate_modules.py` re-derives
the C2–C5 outcomes through the shipped `gvr` modules and asserts they match.

| Claim | Verdict | Added to `gvr` |
|---|---|---|
| C1 HOM strength not predictable from first order | Rule met; weak in substance | `strength.py` (as measurement aid) |
| C2 Report a bound, not a point | Supported | (part of `strength.py`) |
| C3 Signed relations pin, tallies don't | **Refuted as stated**; replaced by the invariance rule | `invariance.py` |
| C4 Impossibility tier | Supported, with one documented blind spot | `impossibility.py` |
| C5 Gate the spec | Supported; **my registered prediction was wrong** | `spec_gate.py` |
| C6 Proven floor ≠ cost | Not testable; documentation only | — |

---

## C1 — Higher-order verifier strength vs first-order prediction

12 functions, 2–3 AST operators per site, exact enumeration of every first-order mutant
(FOM), every 2nd-order mutant (HOM; 1 010 total) and every 3rd-order mutant (4 566 total;
no function exceeded the 20 000 cap).
Verifier: the toolkit's `ReferenceVerifier`, 200 inputs.

* Predictor P0 ("a HOM survives iff all its parts survive") had relative error > 25 % on
  6/12 functions (registered threshold: ≥ half) and pooled survivor recall
  **0.55 (12/22; Wilson 95 % CI 0.35–0.73)** (threshold < 0.80). → **Rule met.**
* Direction: every disagreement but two was *masking* — the HOM survives although a part is
  killed. So first-order results made the verifier look **stronger** than it is.
* **Robustness check (added after the main run, labelled as such).** Re-running each k=2
  survivor against a 25× stronger verifier (5 000 inputs): 7 of the 10 masked survivors are
  *equivalent programs* — two mutations that compose into a correct rewrite
  (`n < 2` → `n <= 1`, `e > 0` → `e >= 1`). Only 3 masked survivors are real verifier gaps,
  and in all 3 the first-order gate had already escalated. In this corpus, higher-order
  analysis **never changed a gate decision for a real reason.**
* Cost: all k=2 enumeration took 2.8 s vs 0.33 s for all FOMs — cheap at this scale; the
  C(m,k) growth only bites on large code.

**Decision.** Added `gvr/strength.py` per the registered rule, but only as an opt-in
measurement (sampled strength + exact interval). It is not wired into `gate` decisions,
and its docstring states the equivalent-mutant caveat.

## C2 — Report a bound

Clopper–Pearson 95 % interval for the HOM survival rate, n ∈ {50, 200}, 1 000 resamples per
function and order: pooled coverage **0.987** (min 0.955); registered threshold 0.93.
Re-derived through the shipped `estimate_strength`: 0.985 / 0.975 / 0.995 on three functions.

Why it matters: at n = 50, samples that contain **zero** survivors while survivors exist
occurred in 11–77 % of runs depending on the function (binom 77 %, insertion_sort 62 %). A
point estimate then reads "100 % strength"; the interval reads "≥ 0.93". → **Supported.**

## C3 — Signed relations vs tallies (the determinant/permanent analogy)

Exact accepted-set enumeration over all integer coefficient vectors in [−3, 3]^d,
50 seeds per cell. Mean number of **wrong** candidates accepted:

| d, m | V_eq (signed, per point) | V_sq (Σr², unsigned) | V_abs (magnitude) | V_vote (majority) | V_sum (Σr, signed aggregate) |
|---|---|---|---|---|---|
| 3, 3 | 0.0 | 0.0 | 1.2 | 2.2 | 2.5 |
| 3, 8 | 0.0 | 0.0 | 1.0 | 0.0 | 1.0 |
| 4, 5 | 0.0 | 0.0 | 1.0 | 1.5 | 6.4 |
| 4, 8 | 0.0 | 0.0 | 1.0 | 0.0 | 6.4 |

* V_eq and V_sq accepted **identical** sets in every seed — an unsigned check pins exactly
  as well as the signed one.
* The signed aggregate V_sum is the **worst** verifier: cancellation hides errors.
* V_abs accepts exactly one wrong candidate once m ≥ 5: the sign-flipped one (its orbit).

All three of hypothesis B's registered predictions held; A's ordering failed.
→ **Claim 3 refuted as stated.** Replacement rule: *a verifier pins an answer only up to
its invariance group; aggregation (sums, votes) adds invariances.* Sign is not the variable.

**Probe vs local gate (200 instances each, d = 4, m = 8).** For V_abs the toolkit's local
±1 gate said AUTO_MERGE in 200/200; a structured-transform probe found the surviving sign
flip in 200/200. On the **shipped physics domain** (conservation of E and L as a verifier
over initial states) the local gate said AUTO_MERGE (8/8 killed); the probe found all 11
rotations survive and correctly saw reflection and time reversal — rediscovering the
hand-built "rotated orbit" limit automatically. Limitation: V_sum's cancellation kernel
was invisible to both (the probe only finds invariances in its library). → Added
`gvr/invariance.py`.

## C4 — Impossibility certificates

Exact rational rank test for affine generator families, 600 instances (k = 3 and k = 5),
ground truth by brute force over the whole integer box:

* **0 false certificates** on 200 possible instances (soundness 100 %).
* 300 / 400 impossible instances certified (75 %): out-of-span 100/100, outside-box
  100/100, fractional-only 100/100, **rank-deficient in-span 0/100** — the one documented
  blind spot (returned as UNDETERMINED, never as "possible").
* Median 0.10 ms per certificate vs 0.57 ms (k=3) and 27 ms (k=5) for `repair` to exhaust
  the same generator and learn only "budget exhausted".

The rank-deficient-impossible class was added after the first run, which had (by my
construction error) only *possible* rank-deficient instances and so over-reported
completeness as 100 %. The registered rule (soundness 100 %, completeness ≥ 50 %) is met
either way. → Added `gvr/impossibility.py`.

## C5 — Gate the spec

3 functions × {correct, vacuous relation, weak sampler, weaker property} + one
wrong-but-strong reference. Crashing mutants are charged to execution, not to relations
(the first draft did not do this and credited a tautology with crash kills — fixed before
the reported run).

| Defect (n = 3 each) | Candidate gate detects | Relation ablation flags |
|---|---|---|
| Vacuous relation | 1/3 | **3/3, localized to the planted relation** |
| Weak sampler | 1/3 | **3/3** (relations that never fire) |
| Weaker property | 2/3 | 1/3 |
| Correct spec (false alarms) | 0/3 | 0/3 |
| Wrong-but-strong reference | not detected | not detected |

My registered prediction — "the spec gate adds no detection beyond the candidate gate" —
was **wrong**: it caught 4 defects the candidate gate missed (gcd and clamp, vacuous and
weak sampler). It is weaker than the candidate gate on weakened properties, so the two are
complementary. Neither catches a spec that precisely encodes the wrong intent. Small
corpus: treat the rates as indicative. → Added `gvr/spec_gate.py`.

## C6 — A proven floor is not a cost

Not an empirical claim. The VP ≠ VNP bounds are asymptotic with unspecified constants
(exp(Ω(log^{4/3} n)) proven vs ~2^n by Ryser's formula). Recorded as a documentation
note in FINDINGS §9; no code.

## Threats to validity

* Small corpora (12 functions for C1/C2, 3 for C5). Rates have wide intervals.
* Mutation operators are a fixed, narrow set; "unexercised" in C5 is relative to them.
* C3 is a synthetic linear setting plus one real domain; C4 covers affine generators only.
* Two post-hoc additions (C1 triage, C4 rank-deficient-impossible class) are labelled as
  such; neither was used to change a registered decision.
