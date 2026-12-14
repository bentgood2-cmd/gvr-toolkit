import Mathlib.Data.Int.GCD

namespace Nat

theorem lhs_gcdB_zero_left {s : ℕ} : gcdB 0 s = 1 := by
  rw [gcdB, xgcd, xgcdAux, Nat.strongRec_eq]

end Nat
