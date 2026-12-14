import Mathlib.Data.Nat.Size

namespace Nat

theorem lhs_size_eq_zero {n : ℕ} : size n = 0 ↔ n = 0 := by
  simpa [Nat.pos_iff_ne_zero, Decidable.not_iff_not] using size_pos

end Nat
