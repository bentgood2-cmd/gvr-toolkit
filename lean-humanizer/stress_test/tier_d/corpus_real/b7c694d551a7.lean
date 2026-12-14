import Mathlib.Analysis.SpecificLimits.Basic

noncomputable section
open Set Function Filter Finset Metric Nat uniformity NNReal ENNReal
open scoped Topology
variable {α : Type*} {β : Type*} {ι : Type*}
section Geometric

theorem lhs_hasSum_geometric_two_p (a : ℝ) : HasSum (fun n : ℕ ↦ a / 2 / 2 ^ n) a := by
  convert
    HasSum.mul_left (a / 2)
      (hasSum_geometric_of_lt_one (le_of_lt one_half_pos) one_half_lt_one) using 1
  · funext n
    simp only [one_div, inv_pow]
    rfl
  · norm_num

end Geometric
end
