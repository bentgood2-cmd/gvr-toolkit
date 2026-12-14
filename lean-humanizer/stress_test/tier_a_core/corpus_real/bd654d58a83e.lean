import Init.Data.String.Decode

namespace ByteArray.utf8DecodeChar?

theorem lhs_isUTF8ContinuationByte_of_assemble₄_eq_some_right {w x y z : UInt8} {c : Char} : assemble₄ w x y z = some c → z.isUTF8ContinuationByte := by
  fun_cases assemble₄ with simp_all

end ByteArray.utf8DecodeChar?
