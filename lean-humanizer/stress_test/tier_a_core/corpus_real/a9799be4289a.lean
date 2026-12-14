import Init.Data.Nat.Div.Basic

namespace Nat

theorem lhs_div_zero (n : Nat) : n / 0 = 0 := by
  rw [div_eq_ite]; simp [Nat.lt_irrefl]

end Nat
