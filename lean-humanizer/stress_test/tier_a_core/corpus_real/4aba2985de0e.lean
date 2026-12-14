import Init.Data.Nat.Lemmas

namespace Nat

theorem lhs_min_add_right_self {a b : Nat} : min a (a + b) = a := by
  simp

end Nat
