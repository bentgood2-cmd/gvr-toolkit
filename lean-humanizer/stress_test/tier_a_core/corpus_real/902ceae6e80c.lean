import Init.Data.String.Basic

universe u
section
end
namespace String

theorem Slice.Pos.lhs_le_of_not_lt {s : Slice} {p q : s.Pos} : ¬q < p → p ≤ q := by
  simp [Slice.Pos.le_iff, Slice.Pos.lt_iff, Pos.Raw.le_iff, Pos.Raw.lt_iff]

end String
