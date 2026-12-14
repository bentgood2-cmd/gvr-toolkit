import Mathlib.Order.Filter.ENNReal

open Filter ENNReal
open scoped NNReal
namespace Real
variable {ι : Type*} {f : Filter ι} {u : ι → ℝ}

theorem lhs_limsInf_of_not_isBounded {f : Filter ℝ} (hf : ¬ f.IsBounded (· ≥ ·)) : limsInf f = 0 := by
  have h : {a : ℝ | ∀ᶠ n in f, a ≤ n} = ∅ := by
    simpa [Set.eq_empty_iff_forall_notMem, IsBounded] using hf
  rw [limsInf, h, sSup_empty]

end Real
