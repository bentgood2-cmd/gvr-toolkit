import Mathlib.Algebra.Order.Group.Action

set_option doc.verso true
set_option doc.verso.suggestions false
variable {ι : Sort*} {M α : Type*}
section Monoid
variable [Monoid M] [Preorder α] [MulAction M α] [CovariantClass M α HSMul.hSMul LE.le]
end Monoid
section Group
variable {G : Type*} [Group G] [PartialOrder α] [MulAction G α]
  [CovariantClass G α HSMul.hSMul LE.le]

theorem lhs_smul_top [OrderTop α] (g : G) : g • (⊤ : α) = ⊤ := by
  simpa using smul_le_smul_left g (le_top : g⁻¹ • (⊤ : α) ≤ ⊤)

end Group
