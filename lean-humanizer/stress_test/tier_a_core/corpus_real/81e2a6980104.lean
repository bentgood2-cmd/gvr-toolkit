import Init.Data.Nat.Div.Lemmas

namespace Nat

theorem lhs_add_mod_eq_sub : (a + b) % c = a % c + b % c - if a % c + b % c < c then 0 else c := by
  conv => rhs; congr; rw [mod_add_mod_eq]
  omega

end Nat
