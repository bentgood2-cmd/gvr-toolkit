import Mathlib.Data.Nat.Prime.Defs

namespace Nat
variable {n : ℕ}
section MinFac

theorem lhs_minFac_pos (n : ℕ) : 0 < minFac n := by
  by_cases n1 : n = 1
  · simp [n1]
  · exact (minFac_prime n1).pos

end MinFac
end Nat
