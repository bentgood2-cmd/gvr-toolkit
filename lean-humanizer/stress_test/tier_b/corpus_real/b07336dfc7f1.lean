import Mathlib.Order.SymmDiff

open Function OrderDual
variable {ι α β : Type*} {π : ι → Type*}
open scoped symmDiff
section GeneralizedCoheytingAlgebra
variable [GeneralizedCoheytingAlgebra α] (a b c : α)
end GeneralizedCoheytingAlgebra
section CoheytingAlgebra
variable [CoheytingAlgebra α] (a : α)

theorem lhs_hnot_symmDiff_self : (￢a) ∆ a = ⊤ := by
  rw [eq_top_iff, symmDiff, hnot_sdiff, sup_sdiff_self]
  exact Codisjoint.top_le codisjoint_hnot_left

end CoheytingAlgebra
