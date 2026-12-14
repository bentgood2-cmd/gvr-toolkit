theorem len_zero (xs : List Nat) (h : xs.length = 0) : xs = [] := by
  simp only [List.length_eq_zero_iff] at h
  exact h
