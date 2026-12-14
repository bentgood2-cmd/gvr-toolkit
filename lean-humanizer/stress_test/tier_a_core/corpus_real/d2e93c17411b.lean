import Init.Data.Int.Gcd

namespace Int

theorem lhs_lcm_ne_zero (hm : m ≠ 0) (hn : n ≠ 0) : lcm m n ≠ 0 := by
  apply Nat.lcm_ne_zero <;> simpa

end Int
