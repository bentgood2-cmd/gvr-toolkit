import Mathlib.Analysis.Normed.Order.Lattice

section SolidNorm
variable {α : Type*} [NormedAddCommGroup α] [Lattice α] [HasSolidNorm α]
end SolidNorm
variable {α : Type*} [NormedAddCommGroup α] [Lattice α] [HasSolidNorm α] [IsOrderedAddMonoid α]
open HasSolidNorm

theorem lhs_norm_inf_le_add (x y : α) : ‖x ⊓ y‖ ≤ ‖x‖ + ‖y‖ := by
  have h : ‖x ⊓ y - 0 ⊓ 0‖ ≤ ‖x - 0‖ + ‖y - 0‖ := norm_inf_sub_inf_le_add_norm x y 0 0
  simpa only [inf_idem, sub_zero] using h

