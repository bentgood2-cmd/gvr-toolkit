import Init.Data.String.Lemmas.Splits

namespace String

theorem Slice.Pos.lhs_sliceFrom_cast {s t : Slice} {hst : s.copy = t.copy} (p q : s.Pos) {h} :
    Slice.Pos.sliceFrom (p.cast hst) (q.cast hst) h =
      (Slice.Pos.sliceFrom p q (by simpa using h)).cast (by simp) := by
  ext1; simp

end String
