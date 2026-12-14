import Mathlib.Order.DirSupClosed

variable {α : Type*} {s t : Set α} {D D₁ D₂ : Set (Set α)}
open Set
section Preorder
variable [Preorder α]

theorem lhs_dirSupInacc_compl : DirSupInacc sᶜ ↔ DirSupClosed s := by
  rw [← dirSupClosed_compl, compl_compl]

end Preorder
