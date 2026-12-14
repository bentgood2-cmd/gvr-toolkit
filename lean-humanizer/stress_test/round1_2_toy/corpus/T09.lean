theorem exists_succ (n : Nat) : ∃ m, m = n + 1 := by
  refine ⟨n + 1, ?_⟩
  rfl
