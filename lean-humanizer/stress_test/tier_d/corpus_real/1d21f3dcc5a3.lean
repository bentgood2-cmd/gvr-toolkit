import Mathlib.Data.Nat.GCD.Basic

namespace Nat
variable {a a₁ a₂ b b₁ b₂ c : ℕ}

theorem lhs_gcd_right_comm (a b c : ℕ) : gcd (gcd a b) c = gcd (gcd a c) b := by
  rw [gcd_assoc, gcd_assoc, gcd_comm b c]

end Nat
