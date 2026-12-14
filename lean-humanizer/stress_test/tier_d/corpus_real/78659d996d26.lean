import Mathlib.Order.KrullDimension

namespace Order
section definitions
end definitions
section height
variable {α β : Type*}
variable [Preorder α] [Preorder β]

theorem lhs_height_le_height_apply_of_strictMono (f : α → β) (hf : StrictMono f) (x : α) :
    height x ≤ height (f x) := by
  simp only [height_eq_iSup_last_eq]
  apply iSup₂_le
  intro p hlast
  apply le_iSup₂_of_le (p.map f hf) (by simp [hlast]) (by simp)

end height
end Order
