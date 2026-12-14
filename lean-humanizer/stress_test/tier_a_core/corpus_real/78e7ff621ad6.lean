import Init.Data.String.Basic

universe u
section
end
namespace String
end String
namespace String
namespace Pos.Raw
end Pos.Raw

theorem Pos.Raw.lhs_prev_zero (s : String) : Pos.Raw.prev s 0 = 0 := by
  rw [Pos.Raw.prev]
  cases s.toList <;> simp [utf8PrevAux, Pos.Raw.le_iff]

end String
