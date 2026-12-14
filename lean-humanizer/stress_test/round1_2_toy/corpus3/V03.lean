theorem len_append_nil (xs : List Nat) : (xs ++ []).length = xs.length := by
  rw [List.append_nil]
