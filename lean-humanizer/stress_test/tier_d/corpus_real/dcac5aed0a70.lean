import Mathlib.Algebra.Group.Units.Defs

open Function
universe u
variable {α : Type u}
namespace Units
section Monoid
variable [Monoid α]
variable (a b : αˣ) {u : αˣ}
end Monoid
section DivisionMonoid
variable [DivisionMonoid α]
end DivisionMonoid
end Units
section Monoid
variable [Monoid α] {a : α}
end Monoid
section IsUnit
variable {M : Type*}

theorem lhs_isUnit_iff_exists [Monoid M] {x : M} : IsUnit x ↔ ∃ b, x * b = 1 ∧ b * x = 1 := by
  refine ⟨fun ⟨u, hu⟩ => ?_, fun ⟨b, h1b, h2b⟩ => ⟨⟨x, b, h1b, h2b⟩, rfl⟩⟩
  subst x
  exact ⟨u.inv, u.val_inv, u.inv_val⟩

end IsUnit
