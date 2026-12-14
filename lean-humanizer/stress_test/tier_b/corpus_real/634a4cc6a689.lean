import Mathlib.Algebra.Ring.Int.Parity

namespace Int
variable {m n : ℤ}

theorem lhs_odd_sign_iff {z : ℤ} : Odd z.sign ↔ z ≠ 0 := by grind

end Int
