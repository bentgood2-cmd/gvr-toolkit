import Init.Data.String.Basic

universe u
section
end
namespace String

theorem Slice.Pos.lhs_lt_cast_iff {s t : Slice} {pos : t.Pos} {pos' : s.Pos} {h : s.copy = t.copy} :
    pos < pos'.cast h ↔ pos.cast h.symm < pos' := by
  simp [Slice.Pos.lt_iff]

end String
