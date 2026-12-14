theorem two_mul_le (n m : Nat) (h : n ≤ m) : 2 * n ≤ 2 * m := by
  have h2 : n + n ≤ m + m := Nat.add_le_add h h
  omega
