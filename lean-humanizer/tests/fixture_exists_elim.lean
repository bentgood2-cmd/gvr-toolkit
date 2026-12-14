theorem exists_elim (f : Nat → Nat) (h : ∃ x, f x = 0) (hf : ∀ y, f y = 0 → y = 3) : ∃ z, z = 3 := by
  obtain ⟨x, hx⟩ := h
  have h3 : x = 3 := hf x hx
  exact ⟨x, h3⟩
