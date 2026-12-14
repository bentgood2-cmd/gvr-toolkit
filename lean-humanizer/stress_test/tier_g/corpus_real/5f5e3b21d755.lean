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
end Semiring
section Ring
variable [Ring α]

theorem lhs_divp_sub_divp_same (a b : α) (u : αˣ) : a /ₚ u - b /ₚ u = (a - b) /ₚ u := by
  rw [sub_eq_add_neg, sub_eq_add_neg, neg_divp, divp_add_divp_same]

end Ring
end Units
