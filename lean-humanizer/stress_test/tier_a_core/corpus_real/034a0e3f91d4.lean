import Init.Data.String.Lemmas.Pattern.TakeDrop.Char

open String.Slice Pattern Model
namespace String
namespace Slice
end Slice

theorem lhs_startsWith_char_eq_false_iff_forall_append {c : Char} {s : String} :
    s.startsWith c = false ↔ ∀ t, s ≠ singleton c ++ t := by
  simp [← Bool.not_eq_true, startsWith_char_iff_exists_append]

end String
