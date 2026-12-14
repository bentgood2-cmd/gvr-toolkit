import Init.Data.String.Lemmas.Pattern.TakeDrop.Char

open String.Slice Pattern Model
namespace String
namespace Slice
end Slice

theorem lhs_startsWith_char_iff_exists_append {c : Char} {s : String} :
    s.startsWith c ↔ ∃ t, s = singleton c ++ t := by
  simp [← startsWith_toSlice, Slice.startsWith_char_iff_exists_append]

end String
