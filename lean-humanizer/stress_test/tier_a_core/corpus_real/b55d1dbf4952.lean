import Init.Data.Nat.Lemmas

namespace Nat

theorem lhs_succ_add_sub_one (n m : Nat) : succ m + n - 1 = m + n := by rw [succ_add, Nat.add_one_sub_one]

end Nat
