import Init.Data.ByteArray.Lemmas

namespace ByteArray

theorem lhs_append_empty {b : ByteArray} : b ++ ByteArray.empty = b := by
  ext1
  simp

end ByteArray
