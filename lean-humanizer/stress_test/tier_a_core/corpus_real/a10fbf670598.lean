import Init.Data.Nat.Lemmas

namespace Nat

theorem lhs_le_and_le_add_one_iff : n ≤ m ∧ m ≤ n + 1 ↔ m = n ∨ m = n + 1 := by omega

end Nat
