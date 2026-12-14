import Init.Data.String.Lemmas.Pattern.TakeDrop.Char

open String.Slice Pattern Model
namespace String
namespace Slice
end Slice

theorem lhs_eq_append_of_dropPrefix_q_char_eq_some {c : Char} {s : String} {res : Slice} (h : s.dropPrefix? c = some res) :
    s = singleton c ++ res.copy := by
  rw [dropPrefix?_eq_dropPrefix?_toSlice] at h
  simpa using Slice.eq_append_of_dropPrefix?_char_eq_some h

end String
