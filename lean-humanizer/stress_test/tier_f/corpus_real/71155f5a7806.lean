import Mathlib.Order.BoundedOrder.Basic

universe u v
variable {α : Type u} {β : Type v}
section OrderTop
section ite
variable [Top α] {p : Prop} [Decidable p]
end ite
section LE
variable [LE α] [OrderTop α] {a : α}
end LE
section Preorder
variable [Preorder α] [OrderTop α] {a b : α}

theorem lhs_not_isMax_iff_lt_top : ¬ IsMax a ↔ a < ⊤ := by
  rw [not_isMax_iff]
  exact ⟨fun ⟨b, hb⟩ ↦ hb.trans_le le_top, fun h ↦ ⟨⊤, h⟩⟩

end Preorder
end OrderTop
