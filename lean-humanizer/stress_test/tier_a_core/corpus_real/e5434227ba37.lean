import Init.Data.String.Lemmas.Splits

namespace String

theorem Slice.Pos.Splits.lhs_prev {s : Slice} {p : s.Pos}
    (h : p.Splits (t₁ ++ singleton c) t₂) : (p.prev h.ne_startPos_of_singleton).Splits t₁ (singleton c ++ t₂) := by
  generalize h.ne_startPos_of_singleton = hp
  obtain ⟨⟨rfl, rfl⟩, rfl⟩ := by simpa using h.eq (splits_prev_right p hp)
  exact splits_prev p hp

end String
