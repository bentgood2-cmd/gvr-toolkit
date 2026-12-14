import Init.Data.String.Lemmas.Order

namespace String

theorem Pos.lhs_sliceTo_le_sliceTo_iff {s : String} {p₀ : s.Pos} {q r : s.Pos} {h₁ h₂} :
    Pos.sliceTo p₀ q h₁ ≤ Pos.sliceTo p₀ r h₂ ↔ q ≤ r := by
  simp [Slice.Pos.le_iff, Pos.le_iff, Pos.Raw.le_iff]

end String
