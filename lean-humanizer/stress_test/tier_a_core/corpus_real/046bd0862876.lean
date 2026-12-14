import Init.Data.Int.LemmasAux

namespace Int

theorem lhs_natCast_ne_zero_iff_pos {n : Nat} : (n : Int) ≠ 0 ↔ 0 < n := by omega

end Int
