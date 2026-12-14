import Mathlib.Algebra.Order.GroupWithZero.Basic

set_option doc.verso true
set_option doc.verso.suggestions false
open Function
variable {α M₀ G₀ : Type*}
section MulZeroClass
variable [MulZeroClass α] {a b c d : α}
section Preorder
variable [Preorder α]
end Preorder
section PartialOrder
variable [PartialOrder α]
end PartialOrder
section LinearOrder
variable [LinearOrder α]
end LinearOrder
end MulZeroClass
section MulOneClass
variable [MulOneClass α] [Zero α] {a b : α}
section Preorder
variable [Preorder α]

theorem lhs_mul_lt_of_lt_one_right [PosMulStrictMono α] (ha : 0 < a) (h : b < 1) : a * b < a := by
  simpa only [mul_one] using mul_lt_mul_of_pos_left h ha

end Preorder
end MulOneClass
