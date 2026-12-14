import Init.Data.String.Lemmas.Pattern.Char

namespace String.Slice.Pattern.Model.Char

theorem lhs_revMatchesAt_iff_splits {c : Char} {s : Slice} {pos : s.Pos} :
    RevMatchesAt c pos ↔ ∃ t₁ t₂, pos.Splits (t₁ ++ singleton c) t₂ := by
  rw [revMatchesAt_iff]
  refine ⟨?_, ?_⟩
  · rintro ⟨h, rfl⟩
    exact ⟨_, _, pos.splits_prev_right h⟩
  · rintro ⟨t₁, t₂, hs⟩
    have hne := hs.ne_startPos_of_singleton
    refine ⟨hne, ?_⟩
    have := hs.eq_left (pos.splits_prev_right hne)
    simp only [append_singleton, push_inj] at this
    exact this.2.symm

end String.Slice.Pattern.Model.Char
