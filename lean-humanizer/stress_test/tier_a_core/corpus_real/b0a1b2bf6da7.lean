import Init.Data.String.Lemmas.Splits

namespace String

theorem Pos.lhs_sliceFrom_cast {s t : String} {hst : s = t} (p q : s.Pos) {h} :
    Pos.sliceFrom (p.cast hst) (q.cast hst) h =
      (Pos.sliceFrom p q (by simpa using h)).cast (by simp) := by
  ext1; simp

end String
