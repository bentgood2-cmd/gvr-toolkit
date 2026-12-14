import Mathlib.SetTheory.Cardinal.Order

open Function Order Set
noncomputable section
universe u v w v' w'
variable {α β : Type u}
namespace Cardinal
end Cardinal
namespace Cardinal

theorem lhs_lift_natCast (n : ℕ) : lift.{u} (n : Cardinal.{v}) = n := by induction n <;> simp [*]

end Cardinal
end
