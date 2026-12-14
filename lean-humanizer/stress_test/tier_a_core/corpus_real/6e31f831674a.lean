import Init.Data.String.Lemmas.Order

namespace String

theorem Pos.lhs_ofSliceTo_lt_iff {s : String} {p₀ : s.Pos} {p : (s.sliceTo p₀).Pos} {q : s.Pos} :
    Pos.ofSliceTo p < q ↔ ∀ h, p < Pos.sliceTo p₀ q h := by
  simp [← Std.not_le, Pos.le_ofSliceTo_iff]

end String
