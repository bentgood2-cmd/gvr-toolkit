import Mathlib.Data.Nat.Log

namespace Nat

theorem lhs_log_lt_of_lt_pow_p {b x y : ℕ} (hx : x ≠ 0) (hlt : y < b ^ x) : log b y < x := by
  rcases eq_or_ne y 0 with rfl | hy
  · grind [log_zero_right]
  · exact log_lt_of_lt_pow hy hlt

end Nat
