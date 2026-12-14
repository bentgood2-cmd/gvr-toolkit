import Mathlib.Data.Nat.Prime.Basic

namespace Nat
variable {n : ℕ}
section
end

theorem lhs_not_prime_iff_exists_mul_eq {n : ℕ} (h : 2 ≤ n) :
    (¬Prime n) ↔ ∃ a b, a < n ∧ b < n ∧ a * b = n := by
  rw [prime_iff_not_exists_mul_eq, and_iff_right h, Classical.not_not]

end Nat
