import Init.Data.String.Lemmas.Splits

namespace String

theorem Slice.Pos.Splits.lhs_lt_iff_exists_eq_append {s : Slice} {p₁ p₂ : s.Pos} {t₁ t₂ t₃ t₄ : String}
    (h : p₁.Splits t₁ t₂) (h' : p₂.Splits t₃ t₄) :
    p₁ < p₂ ↔ ∃ t₅, t₅ ≠ "" ∧ t₃ = t₁ ++ t₅ ∧ t₂ = t₅ ++ t₄ := by
  rw [Std.lt_iff_le_and_ne, h.le_iff_exists_eq_append h']
  refine ⟨?_, ?_⟩
  · rintro ⟨⟨t₅, ⟨rfl, rfl⟩⟩, h₂⟩
    refine ⟨t₅, fun hx => ?_, rfl, rfl⟩
    simp [hx] at h h'
    exact h₂ (h.pos_eq h')
  · rintro ⟨t₅, ⟨ht₅, rfl, rfl⟩⟩
    refine ⟨⟨t₅, rfl, rfl⟩, fun hx => ht₅ ?_⟩
    have := h.eq_left (hx ▸ h')
    simpa [eq_comm (a := t₁)] using (h.eq_left (hx ▸ h') :)

end String
