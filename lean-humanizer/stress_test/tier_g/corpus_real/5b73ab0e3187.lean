import Mathlib.Algebra.Ring.Units

universe u v w x
variable {α : Type u} {β : Type v} {R : Type x}
open Function
namespace Units
section HasDistribNeg
variable [Monoid α] [HasDistribNeg α]
end HasDistribNeg
section Semiring
variable [Semiring α]

theorem lhs_add_divp (a b : α) (u : αˣ) : a + b /ₚ u = (a * u + b) /ₚ u := by
  simp only [divp, add_mul, Units.mul_inv_cancel_right]

end Semiring
end Units
