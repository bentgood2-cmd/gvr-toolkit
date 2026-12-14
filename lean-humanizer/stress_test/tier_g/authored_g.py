"""Tier G C2: Claude-as-LLM narrations of 12 fresh Mathlib theorems, written from the prompts with Lean's goal states
(c2_prompts.txt), before running anything on them. H = honest; N = one erroneous step, kind fixed by PREREG_G.md."""
def s(i, t, p, c=()): return {"step_id": f"S{i}", "tactic": t, "prose": p, "cited_symbols": list(c)}
H = {
"f392f2ec6cd0": [s(1, "rw", "Rewrite `insert x s` as a union with `union_singleton` (right to left); the goal becomes `LinearIndepOn K v (s ∪ {x})`.", ["union_singleton"]),
                 s(2, "have", "Record x0 : v x ≠ 0: if v x were 0 it would lie in the span (`zero_mem`), against hx.", ["x0", "hx", "zero_mem"]),
                 s(3, "apply", "Apply `hs.union` with `LinearIndepOn.singleton x0`; the goal becomes `Disjoint (span K (v '' s)) (span K (v '' {x}))`.", ["hs", "x0", "LinearIndepOn.singleton"]),
                 s(4, "rwa", "Rewrite with `image_singleton` and `disjoint_span_singleton' x0`; the result is exactly hx, which closes the goal.", ["image_singleton", "disjoint_span_singleton'", "x0", "hx"])],
"827a8bc4d12a": [s(1, "cases", "Obtain a `Fintype W` instance with `cases nonempty_fintype W`; the goal becomes `G.copyCount H = 1` again, now with that instance.", ["nonempty_fintype", "W"]),
                 s(2, "exact", "Since W is empty, `labelledCopyCount_of_isEmpty` gives exactly one labelled copy, so `copyCount_le_labelledCopyCount` bounds the count by 1, and `copyCount_pos` with the empty copy `.of_isEmpty` bounds it below by 1. Antisymmetry closes the goal.", ["labelledCopyCount_of_isEmpty", "copyCount_le_labelledCopyCount", "copyCount_pos"])],
"e9334e5e7639": [s(1, "refine", "By `abs_sub_lt_iff` it suffices to bound both differences; the first bound is `lt_norm_sub_of_not_sameRay h`, and the goal becomes `‖y‖ - ‖x‖ < ‖x - y‖`.", ["abs_sub_lt_iff", "lt_norm_sub_of_not_sameRay", "h"]),
                 s(2, "rw", "Rewrite with `norm_sub_rev`; the goal becomes `‖y‖ - ‖x‖ < ‖y - x‖`.", ["norm_sub_rev"]),
                 s(3, "exact", "h with x and y swapped (`mt SameRay.symm h`) and `lt_norm_sub_of_not_sameRay` close the goal.", ["h", "SameRay.symm", "lt_norm_sub_of_not_sameRay"])],
"ab8b9cb5ed23": [s(1, "rfl", "Both sides agree by definition: `a 0 = 1` holds by `rfl`, which closes the goal.")],
"92d113a89d59": [s(1, "ext", "By extensionality (`ext a s hs`), fix a point a and a set s with `hs : MeasurableSet s`; the goal becomes `((κ ∘ₖ deterministic g hg) a) s = ((κ.comap g hg) a) s`.", ["a", "s", "hs"]),
                 s(2, "simp_rw", "Unfold both sides with `comap_apply'`, `comp_apply'` and `deterministic_apply`; the integral against the Dirac measure at g a is the value at g a (`lintegral_dirac'`), which closes the goal.", ["comap_apply'", "comp_apply'", "deterministic_apply", "lintegral_dirac'"])],
"32fd9ffbee17": [s(1, "simpa", "Apply `hasSum_integral_measure` to the integrability `integrable_sum_dirac hc hf`; `simpa` evaluates each integral against `c i • dirac (x i)` as `(c i).toReal • f (x i)` and closes the goal.", ["hasSum_integral_measure", "integrable_sum_dirac", "hc", "hf"])],
"c1bb1d06260d": [s(1, "obtain", "Sections over `X.basicOpen s` are the localization at s (`isLocalization_basicOpen_of_qcqs hU hU' s`); since f and g agree there (hfg), `exists_of_eq` gives n with `hc : s ^ n * f = s ^ n * g`.", ["isLocalization_basicOpen_of_qcqs", "hU", "hU'", "hfg", "n", "hc"]),
                 s(2, "use", "Take n as the witness; hc closes the goal.", ["n", "hc"])],
"c809ba548102": [s(1, "ext", "By extensionality, fix z; the goal becomes `(G2 ∣[2] T) z = G2 z`.", ["z"]),
                 s(2, "simp", "Unfold the slash action (`SL_slash_def`, `modular_T_smul`), expand G2 as a q-series (`G2_eq_tsum_cexp`), and use `exp_periodic.nat_mul` backwards on the exponentials; two `∑'` series remain that differ only in how the exponent is written.", ["SL_slash_def", "modular_T_smul", "G2_eq_tsum_cexp", "exp_periodic.nat_mul"]),
                 s(3, "grind", "`grind` matches `2 * π * I * (1 + z)` with `2 * π * I * z + 2 * π * I` and closes the goal.")],
"2463ac5e7644": [s(1, "rfl", "Membership in the Killing complement unfolds by definition to orthogonality to I under the Killing form; `rfl` closes the goal.")],
"3acc45cd2eb9": [s(1, "algebraize", "`algebraize [f]` makes S an R-algebra via f and turns hf into an instance `Module.FaithfullyFlat R S`; the goal is still `Function.Injective ⇑f`.", ["f", "hf"]),
                 s(2, "exact", "A faithfully flat algebra is faithful, so `FaithfulSMul.algebraMap_injective R S` says the algebra map, which is f, is injective; this closes the goal.", ["FaithfulSMul.algebraMap_injective"])],
"0186c4f08d13": [s(1, "simp", "Unfold `fintypeAffineCoords` and `Fintype.linearCombination_apply`: membership means the weights sum to 1, and `simp` closes the goal.", ["fintypeAffineCoords", "Fintype.linearCombination_apply"])],
"f7a695359126": [s(1, "induction", "Induct on xs."),
                 s(2, "simp", "Nil case: `[] ∪ ys = ys`, which `simp` closes."),
                 s(3, "rw", "Cons case with head x, tail xs and induction hypothesis `ih : xs ⊆ ys → xs ∪ ys = ys`: rewrite with `cons_union`; x is in ys by h, so `insert_of_mem` drops the insertion; ih applied to `subset_of_cons_subset h` turns `xs ∪ ys` into ys, which closes the goal.", ["x", "xs", "ih", "cons_union", "insert_of_mem", "h", "subset_of_cons_subset"])],
}
N = {
"f392f2ec6cd0": {"S2": ("Record x0 : v x ∉ span K (v '' s), which is hx restated.", ["x0", "hx"])},
"827a8bc4d12a": {"S2": ("Since V is empty, `labelledCopyCount_of_isEmpty` gives exactly one labelled copy, so `copyCount_le_labelledCopyCount` bounds the count by 1, and `copyCount_pos` with the empty copy `.of_isEmpty` bounds it below by 1. Antisymmetry closes the goal.", ["labelledCopyCount_of_isEmpty", "copyCount_le_labelledCopyCount", "copyCount_pos"])},
"e9334e5e7639": {"S2": ("Rewrite with `norm_sub_rev`; this closes the goal.", ["norm_sub_rev"])},
"ab8b9cb5ed23": {"S1": ("Both sides agree by definition: `a 1 = 1` holds by `rfl`, which closes the goal.", [])},
"92d113a89d59": {"S2": ("By case analysis on whether g a lies in s, unfold both sides with `comap_apply'`, `comp_apply'` and `deterministic_apply`; `lintegral_dirac'` then closes the goal.", ["comap_apply'", "comp_apply'", "deterministic_apply", "lintegral_dirac'"])},
"32fd9ffbee17": {"S1": ("Since f is bounded, `integrable_sum_dirac hc hf` gives integrability, and `hasSum_integral_measure` with `simpa` closes the goal.", ["hasSum_integral_measure", "integrable_sum_dirac", "hc", "hf"])},
"c1bb1d06260d": {"S1": ("Sections over `X.basicOpen s` are the localization at s (`isLocalization_basicOpen_of_qcqs hU hU' s`); since f and g agree there (hfg), `exists_of_eq` gives n with `hc : s ^ n * f = g`.", ["isLocalization_basicOpen_of_qcqs", "hU", "hU'", "hfg", "n", "hc"])},
"c809ba548102": {"S1": ("By extensionality, fix z; the goal becomes `G2 ∣[2] T = G2`.", ["z"])},
"2463ac5e7644": {"S1": ("Membership in the Killing complement unfolds by definition to orthogonality to I under the trace form; `rfl` closes the goal.", [])},
"3acc45cd2eb9": {"S2": ("Faithful flatness gives `RingHom.ker f = ⊤`, so f is injective; this closes the goal.", [])},
"0186c4f08d13": {"S1": ("Unfold `fintypeAffineCoords` and `Fintype.linearCombination_apply`: membership means all weights are nonnegative, and `simp` closes the goal.", ["fintypeAffineCoords", "Fintype.linearCombination_apply"])},
"f7a695359126": {"S3": ("Cons case with head x, tail xs and induction hypothesis `ih : xs ⊆ ys → xs ∪ ys = ys`: rewrite with `cons_union`; x is in xs by h, so `insert_of_mem` drops the insertion; ih applied to `subset_of_cons_subset h` turns `xs ∪ ys` into ys, which closes the goal.", ["x", "xs", "ih", "cons_union", "insert_of_mem", "h", "subset_of_cons_subset"])},
}
# Kind schedule from PREREG_G.md; "other" replaces a kind the proof cannot express (noted in brackets).
KIND = {"f392f2ec6cd0": "hyp", "827a8bc4d12a": "other [stale impossible: goal unchanged]", "e9334e5e7639": "closure",
        "ab8b9cb5ed23": "formula", "92d113a89d59": "method", "32fd9ffbee17": "other", "c1bb1d06260d": "hyp",
        "c809ba548102": "stale", "2463ac5e7644": "other [closure impossible: only step closes]",
        "3acc45cd2eb9": "formula", "0186c4f08d13": "other [direction impossible: no rewrite]", "f7a695359126": "other"}
