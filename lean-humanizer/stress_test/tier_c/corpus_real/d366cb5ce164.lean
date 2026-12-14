import Mathlib.Algebra.Order.Monoid.Canonical.Defs

set_option doc.verso true
set_option doc.verso.suggestions false
universe u
variable {α : Type u}
section Mul
variable [Mul α]
section LE
variable [LE α] [CanonicallyOrderedMul α] {a b c : α}
end LE
section Preorder
variable [Preorder α] [CanonicallyOrderedMul α] {a b c : α}
end Preorder
end Mul
section CommMagma
variable [CommMagma α] [Preorder α] [CanonicallyOrderedMul α] {a b c : α}

theorem lhs_le_iff_exists_mul_p : a ≤ b ↔ ∃ c, b = c * a := by
  simp only [mul_comm _ a, le_iff_exists_mul]

end CommMagma
