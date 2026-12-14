import Init.Data.Nat.Bitwise.Basic

namespace Nat

theorem lhs_shiftRight_le (m n : Nat) : m >>> n ≤ m := by
  simp only [shiftRight_eq_div_pow]
  apply Nat.div_le_self

end Nat
