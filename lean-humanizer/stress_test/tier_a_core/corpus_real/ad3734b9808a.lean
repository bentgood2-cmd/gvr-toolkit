import Init.Data.String.Lemmas.Pattern.Basic

set_option doc.verso true
namespace String.Slice.Pattern.Model

theorem lhs_matchesAt_cast_iff {pat : ρ} [PatternModel pat] {s t : Slice} (hst : s.copy = t.copy)
    {pos : s.Pos} : MatchesAt pat (pos.cast hst) ↔ MatchesAt pat pos := by
  simp only [matchesAt_iff_exists_isLongestMatchAt]
  refine ⟨fun ⟨endPos, h⟩ => ?_, fun ⟨endPos, h⟩ => ?_⟩
  · exact ⟨endPos.cast hst.symm, by simpa [← isLongestMatchAt_cast_iff hst]⟩
  · exact ⟨endPos.cast hst, by simpa⟩

end String.Slice.Pattern.Model
