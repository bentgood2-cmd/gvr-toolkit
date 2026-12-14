import Init.Data.String.Decode

namespace ByteArray.utf8DecodeChar?

theorem lhs_isUTF8ContinuationByte_of_assemble₂_eq_some {w x : UInt8} {c : Char} : assemble₂ w x = some c → x.isUTF8ContinuationByte := by
  fun_cases assemble₂ with simp_all

end ByteArray.utf8DecodeChar?
