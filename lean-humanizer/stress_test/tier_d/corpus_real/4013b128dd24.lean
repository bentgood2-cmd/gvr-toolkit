import Mathlib.GroupTheory.Finiteness

open scoped Finset
section
open Pointwise
section Mul
variable {M M' : Type*} [Mul M] [Mul M']

theorem lhs_isAddFG_additive_iff : IsAddFG (Additive M) ↔ IsMulFG M := by
  rw [← isMulFG_multiplicative_iff, isMulFG_congr (MulEquiv.multiplicativeAdditive M)]

end Mul
end
