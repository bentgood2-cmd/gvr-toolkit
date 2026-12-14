theorem sub_add_cancel' (a b : Nat) (h : b ≤ a) : a - b + b = a := by
  have h1 : a - b + b = a := Nat.sub_add_cancel h
  exact h1
