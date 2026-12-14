import Mathlib.Algebra.Divisibility.Units

variable {α : Type*}
namespace Units
section Monoid
variable [Monoid α] {a b : α} {u : αˣ}
end Monoid
section CommMonoid
variable [CommMonoid α] {a b : α} {u : αˣ}
end CommMonoid
end Units
namespace IsUnit
section Monoid
variable [Monoid α] {a b u : α}
end Monoid
section CommMonoid
variable [CommMonoid α] {a b u : α}

theorem lhs_mul_left_dvd (hu : IsUnit u) : u * a ∣ b ↔ a ∣ b := by
  rcases hu with ⟨u, rfl⟩
  apply Units.mul_left_dvd

end CommMonoid
end IsUnit
