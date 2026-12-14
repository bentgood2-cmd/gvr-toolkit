theorem le_max' (a b : Nat) : a ≤ max a b := by
  exact Nat.le_max_left a b
