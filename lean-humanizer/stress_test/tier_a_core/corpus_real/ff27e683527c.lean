import Init.Data.String.Lemmas.Pattern.TakeDrop.Basic

open String.Slice Pattern Model
namespace String
namespace Slice

theorem Pattern.Model.lhs_isLongestRevMatchAtChain_skipSuffixWhile {ρ : Type} (pat : ρ) [PatternModel pat]
    [BackwardPattern pat] [LawfulBackwardPatternModel pat] (s : Slice) :
    IsLongestRevMatchAtChain pat (s.skipSuffixWhile pat) s.endPos := by
  simpa [skipSuffixWhile_eq_revSkipWhile_endPos] using Pos.isLongestRevMatchAtChain_revSkipWhile pat s.endPos

end Slice
end String
