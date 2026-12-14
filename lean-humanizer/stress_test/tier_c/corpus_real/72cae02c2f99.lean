import Mathlib.Order.Comparable

open Function Relation
variable {α : Type*} {a b c d : α}
section Relation
variable (r : α → α → Prop)
variable {r}
end Relation
section LE
variable [LE α]
end LE
section Preorder
variable [Preorder α]
end Preorder

theorem lhs_lt_or_eq_or_gt_or_incompRel [PartialOrder α] (a b : α) :
    a < b ∨ a = b ∨ b < a ∨ IncompRel (· ≤ ·) a b := by
  simpa using lt_or_antisymmRel_or_gt_or_incompRel a b

