import Init.Data.String.Lemmas.Order

namespace String

theorem Pos.lhs_lt_sliceFrom_iff {s : String} {p₀ : s.Pos} {p : (s.sliceFrom p₀).Pos} {q : s.Pos} {h} :
    p < Pos.sliceFrom p₀ q h ↔ Pos.ofSliceFrom p < q := by
  simp [ofSliceFrom_lt_iff, h]

end String
