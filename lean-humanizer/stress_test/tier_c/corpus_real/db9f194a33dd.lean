import Mathlib.Topology.MetricSpace.PiNat

open scoped Finset
noncomputable section
open Topology TopologicalSpace Set Metric Filter Function
attribute [local simp] pow_le_pow_iff_right₀ one_lt_two inv_le_inv₀ zero_le_two zero_lt_two
variable {E : ℕ → Type*}
namespace PiNat
section Res
variable {α : Type*}
open List
end Res
attribute [local instance] PiNat.dist

theorem lhs_dist_nonneg (x y : ∀ n, E n) : 0 ≤ dist x y := by
  rcases eq_or_ne x y with (rfl | h)
  · simp [dist]
  · simp [dist, h]

end PiNat
end
