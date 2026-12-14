-- Sample Lean 4 theorem exercising simp only, calc, and omega
theorem calc_and_bound (n m : Nat) (h : n = m) : n + 0 ≤ m + 1 := by
  simp only [Nat.add_zero]
  calc
    n = m := h
    _ ≤ m + 1 := by omega
