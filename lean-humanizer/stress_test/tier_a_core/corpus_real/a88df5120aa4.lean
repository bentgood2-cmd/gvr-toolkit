import Init.Data.String.Lemmas.Basic

namespace String
section Iterate

theorem Slice.lhs_sliceFrom_sliceTo {s : Slice} {pos pos'} :
    (s.sliceTo pos).sliceFrom pos' =
      s.slice (Slice.Pos.ofSliceTo pos') pos Slice.Pos.ofSliceTo_le := by
  ext <;> simp

end Iterate
end String
