import Mathlib.Data.Int.ModEq

namespace AddCommGroup
variable {G : Type*} [AddCommGroupWithOne G] [CharZero G]

theorem lhs_intCast_modEq_intCast_p {a b : ℤ} {n : ℕ} : a ≡ b [PMOD (n : G)] ↔ a ≡ b [PMOD (n : ℤ)] := by
  simpa using intCast_modEq_intCast (G := G) (z := n)

end AddCommGroup
