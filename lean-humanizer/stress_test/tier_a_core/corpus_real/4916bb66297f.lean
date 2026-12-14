import Init.Data.String.Lemmas.Basic

namespace String
section Iterate
end Iterate
namespace Slice.Pos

theorem lhs_nextn_zero {s : Slice} {p : s.Pos} : p.nextn 0 = p := by
  simp [nextn]

end Slice.Pos
end String
