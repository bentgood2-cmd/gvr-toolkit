import Init.Data.String.Lemmas.FindPos

namespace String
namespace Slice

theorem Pos.lhs_prev_q_eq_none_iff {s : Slice} {p : s.Pos} : p.prev? = none ↔ p = s.startPos := by
  simp [Pos.prev?]

end Slice
end String
