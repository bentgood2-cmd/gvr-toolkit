import Mathlib.Algebra.Order.Group.Unbundled.Basic

set_option doc.verso true
set_option doc.verso.suggestions false
universe u
variable {α : Type u}
section Group
variable [Group α]
section MulLeftMono
variable [LE α] [MulLeftMono α] {a b c : α}
end MulLeftMono
section MulLeftStrictMono
variable [LT α] [MulLeftStrictMono α] {a b c : α}
end MulLeftStrictMono
section MulRightMono
variable [LE α] [MulRightMono α] {a b c : α}
end MulRightMono
section MulRightStrictMono
variable [LT α] [MulRightStrictMono α] {a b c : α}

theorem lhs_lt_mul_inv_iff_lt : 1 < a * b⁻¹ ↔ b < a := by
  rw [← mul_lt_mul_iff_right b, one_mul, inv_mul_cancel_right]

end MulRightStrictMono
end Group
