import Mathlib.Algebra.Order.Sub.Defs

variable {α : Type*}
section Add
variable [Preorder α] [Add α] [Sub α] [OrderedSub α] {a b : α}
end Add
section OrderedAddCommSemigroup
section Preorder
variable [Preorder α]
section AddCommSemigroup
variable [AddCommSemigroup α] [Sub α] [OrderedSub α] {a b c d : α}
section Cov
variable [AddLeftMono α]

theorem lhs_add_le_add_add_tsub : a + b ≤ a + c + (b - c) := by grw [add_assoc, ← le_add_tsub]

end Cov
end AddCommSemigroup
end Preorder
end OrderedAddCommSemigroup
