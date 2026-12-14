import Init.Data.String.Lemmas.Order

namespace String

theorem Slice.Pos.lhs_ofSliceTo_lt_ofSliceTo_iff {s : Slice} {p : s.Pos}
    {q r : (s.sliceTo p).Pos} : Slice.Pos.ofSliceTo q < Slice.Pos.ofSliceTo r ↔ q < r := by
  simp [Slice.Pos.lt_iff, Pos.Raw.lt_iff]

end String
