import Mathlib.Algebra.Order.Field.Basic

open Function OrderDual
variable {α β : Type*}
section PartialOrderedSemifield
variable [Semifield α] [PartialOrder α] [PosMulReflectLT α] {a b c d e : α} {m n : ℤ}
attribute [local instance] PosMulReflectLT.toMulPosReflectLT
variable [IsStrictOrderedRing α]
end PartialOrderedSemifield
section LinearOrderedSemifield
variable {α : Type*} [Semifield α] [LinearOrder α] [IsStrictOrderedRing α] {a b c : α}
end LinearOrderedSemifield
section PartialOrderedField
variable [Field α] [PartialOrder α] [PosMulReflectLT α] [IsStrictOrderedRing α]
  {a b c d : α}
attribute [local instance] PosMulReflectLT.toMulPosReflectLT

theorem lhs_div_lt_div_right_of_neg (hc : c < 0) : a / c < b / c ↔ b < a := by
  rw [div_lt_iff_of_neg hc, div_mul_cancel₀ _ hc.ne]

end PartialOrderedField
