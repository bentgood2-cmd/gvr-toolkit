theorem mul_zero' (n : Nat) : n * 0 = 0 := by
  induction n with
  | zero => rfl
  | succ k ih =>
    simp
