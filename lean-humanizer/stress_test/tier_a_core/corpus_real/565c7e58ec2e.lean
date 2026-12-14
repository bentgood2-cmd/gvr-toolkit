import Init.Data.String.Lemmas.Pattern.Pred

namespace String.Slice.Pattern.Model.CharPred
namespace Decidable

theorem lhs_revMatchesAt_iff {p : Char → Prop} [DecidablePred p] {s : Slice} {pos : s.Pos} :
    RevMatchesAt p pos ↔ ∃ (h : pos ≠ s.startPos), p ((pos.prev h).get (by simp)) := by
  simp [revMatchesAt_iff_exists_isLongestRevMatchAt, isLongestRevMatchAt_iff, exists_comm]

end Decidable
end String.Slice.Pattern.Model.CharPred
