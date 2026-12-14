import Init.Data.String.Lemmas.Pattern.Basic

set_option doc.verso true
namespace String.Slice.Pattern.Model

theorem lhs_matchesAt_iff_exists_isMatch {pat : ρ} [PatternModel pat] {s : Slice}
    {pos : s.Pos} :
    MatchesAt pat pos ↔ ∃ (endPos : s.Pos), ∃ h, IsMatch pat (pos.sliceFrom endPos h) := by
  refine ⟨fun ⟨p, h⟩ => ⟨p, h.le, h.isLongestMatch_sliceFrom.isMatch⟩, fun ⟨p, h₁, h₂⟩ => ?_⟩
  obtain ⟨q, hq⟩ := h₂.exists_isLongestMatch
  exact ⟨Pos.ofSliceFrom q,
    ⟨Std.le_trans h₁ (by simpa [← Pos.ofSliceFrom_le_ofSliceFrom_iff] using hq.le_of_isMatch h₂),
     by simpa using hq⟩⟩

end String.Slice.Pattern.Model
