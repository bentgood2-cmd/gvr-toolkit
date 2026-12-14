import Init.Data.String.Lemmas.Pattern.TakeDrop.Pred

open String.Slice Pattern Model
namespace String
namespace Slice

theorem Pos.lhs_apply_skipWhile_bool_eq_false {p : Char → Bool} {s : Slice} {pos : s.Pos} {h} :
    p ((pos.skipWhile p).get h) = false := by
  have := Pattern.Model.Pos.not_matchesAt_skipWhile p pos
  simp_all [CharPred.matchesAt_iff]

end Slice
end String
