import Init.Data.String.Lemmas.Splits

namespace String

theorem Pos.Splits.lhs_toByteArray_eq_right {s : String} {p : s.Pos} {t₁ t₂ : String} (h : p.Splits t₁ t₂) :
    t₂.toByteArray = s.toByteArray.extract p.offset.byteIdx s.toByteArray.size := by
  rw [(splits_toSlice_iff.2 h).toByteArray_eq_right, copy_toSlice, Pos.offset_toSlice]

end String
