import Mathlib.Algebra.Order.Group.PosPart

open Function
variable {α : Type*}
section Lattice
variable [Lattice α]
section DivInvMonoid
variable [DivInvMonoid α] {a b : α}

theorem lhs_oneLePart_max (a b : α) : (max a b)⁺ᵐ = max a⁺ᵐ b⁺ᵐ := by
  simp [oneLePart, sup_sup_distrib_right]

end DivInvMonoid
end Lattice
