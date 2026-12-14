import Mathlib.Order.Cover

open Set OrderDual
variable {α β : Type*}
section WeaklyCovers
section Preorder
variable [Preorder α] [Preorder β] {a b c : α}
end Preorder
section PartialOrder
variable [PartialOrder α] {a b c : α}
end PartialOrder
section SemilatticeSup
variable [SemilatticeSup α] {a b c : α}
end SemilatticeSup
end WeaklyCovers
section LT
variable [LT α] {a b : α}
end LT
section Preorder
variable [Preorder α] [Preorder β] {a b c : α}

theorem lhs_top_wcovBy_iff [OrderTop α] {a : α} : ⊤ ⩿ a ↔ ⊤ ≤ a := by
  simp [wcovBy_iff_covBy_or_le_and_le]

end Preorder
