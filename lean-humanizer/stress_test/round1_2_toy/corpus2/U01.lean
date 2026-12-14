theorem append_nil' (xs : List Nat) : xs ++ [] = xs := by
  induction xs with
  | nil => rfl
  | cons y ys ih =>
    rw [List.cons_append]
    rw [ih]
