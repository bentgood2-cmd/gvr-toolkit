import Init.Data.String.Decode

namespace ByteArray.utf8DecodeChar?
end ByteArray.utf8DecodeChar?
open ByteArray.utf8DecodeChar?

theorem List.lhs_utf8DecodeChar_q_utf8Encode_singleton_append {b : ByteArray} {c : Char} :
    ByteArray.utf8DecodeChar? ([c].utf8Encode ++ b) 0 = some c := by
  rw [List.utf8Encode, List.flatMap_cons, List.toByteArray_append,
    List.flatMap_nil, List.toByteArray_nil, ByteArray.append_empty,
    ByteArray.utf8DecodeChar?_utf8EncodeChar_append]

