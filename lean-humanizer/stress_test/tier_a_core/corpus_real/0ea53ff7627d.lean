import Init.Data.String.Lemmas.Pattern.TakeDrop.Basic

open String.Slice Pattern Model
namespace String
namespace Slice

theorem Pattern.Model.Pos.lhs_skipWhile_eq_self {ρ : Type} {pat : ρ} [PatternModel pat]
    [ForwardPattern pat] [LawfulForwardPatternModel pat] {s : Slice} {pos : s.Pos}
    (h : ¬ MatchesAt pat pos) : pos.skipWhile pat = pos := by
  rw [← matchAt?_eq_none_iff, ← skip?_eq_matchAt?] at h
  rw [Pos.skipWhile, h]

end Slice
end String
