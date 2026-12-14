theorem le_add_bound (a b : Nat) (h : a ≤ b) : a < b + 1 := by
  have hb : b < b + 1 := Nat.lt_succ_self b
  omega
