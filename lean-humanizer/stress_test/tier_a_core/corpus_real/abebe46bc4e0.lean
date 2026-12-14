import Init.Data.String.Lemmas.Basic

namespace String
section Iterate
end Iterate

theorem lhs_copy_toByteArray_sliceTo {s : String} {pos : s.Pos} :
    (s.sliceTo pos).copy.toByteArray = s.toByteArray.extract 0 pos.offset.byteIdx := by
  simp [Slice.toByteArray_copy]

end String
