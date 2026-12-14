theorem four_le_sq (n : Nat) (h : 2 ≤ n) : 4 ≤ n * n := by
  have h2 : 2 * 2 ≤ n * n := Nat.mul_le_mul h h
  omega
