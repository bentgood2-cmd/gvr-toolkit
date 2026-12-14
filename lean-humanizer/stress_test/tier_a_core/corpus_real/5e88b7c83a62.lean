import Init.Data.String.Decode

namespace ByteArray.utf8DecodeChar?
end ByteArray.utf8DecodeChar?
open ByteArray.utf8DecodeChar?

theorem List.lhs_utf8DecodeChar_utf8Encode_cons {l : List Char} {c : Char} {h} :
    ByteArray.utf8DecodeChar (c::l).utf8Encode 0 h = c := by
  simp [ByteArray.utf8DecodeChar]

