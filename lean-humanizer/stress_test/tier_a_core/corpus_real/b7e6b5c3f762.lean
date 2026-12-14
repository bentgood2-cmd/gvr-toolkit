import Init.Data.String.Lemmas.Pattern.Find.Pred

namespace String.Slice

theorem Pos.lhs_find_q_bool_eq_some_iff {p : Char → Bool} {s : Slice} {pos pos' : s.Pos} :
    pos.find? p = some pos' ↔
      pos ≤ pos' ∧ (∃ h, p (pos'.get h)) ∧
        ∀ pos'', pos ≤ pos'' → (h' : pos'' < pos') →
          p (pos''.get (Pos.ne_endPos_of_lt h')) = false := by
  grind [Pattern.Model.posFind?_eq_some_iff, Pattern.Model.CharPred.matchesAt_iff]

end String.Slice
