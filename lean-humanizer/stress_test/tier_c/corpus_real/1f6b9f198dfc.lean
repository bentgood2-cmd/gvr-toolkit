import Mathlib.Order.Cofinal

open Set
variable {α β : Type*}
section LE
variable [LE α]
end LE
section Preorder
variable [Preorder α] [Preorder β]

theorem lhs_not_isCofinal_Iio (x : α) : ¬ IsCofinal (Iio x) := by
  intro hx
  have := hx x
  grind

end Preorder
