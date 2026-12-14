import Mathlib.Data.ENat.Basic

set_option doc.verso true
set_option doc.verso.suggestions false
open Function
namespace ENat
variable {a b c d m n : ℕ∞}

theorem lhs_lift_eq_toNat_of_lt_top {x : ℕ∞} (hx : x < ⊤) : x.lift hx = x.toNat := by
  rcases x with ⟨⟩ | x
  · contradiction
  · rfl

end ENat
