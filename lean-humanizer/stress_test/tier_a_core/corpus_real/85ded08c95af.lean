import Init.Data.String.Lemmas.Pattern.TakeDrop.Pred

open String.Slice Pattern Model
namespace String
namespace Slice

theorem Pos.lhs_skipWhile_bool_eq_self_iff_get {p : Char → Bool} {s : Slice} {pos : s.Pos} :
    pos.skipWhile p = pos ↔ ∀ h, p (pos.get h) = false := by
  simp [Pattern.Model.Pos.skipWhile_eq_self_iff, CharPred.matchesAt_iff]

end Slice
end String
