import Mathlib.Algebra.GroupWithZero.Units.Basic

set_option doc.verso true
set_option doc.verso.suggestions false
variable {α M₀ G₀ : Type*}
variable [MonoidWithZero M₀]
namespace Units
end Units
namespace IsUnit
end IsUnit
namespace Ring

theorem lhs_inverse_unit (u : M₀ˣ) : (u : M₀)⁻¹ʳ = (u⁻¹ : M₀ˣ) := by
  rw [inverse, dite_eq_left u.isUnit, IsUnit.unit_of_val_units]

end Ring
