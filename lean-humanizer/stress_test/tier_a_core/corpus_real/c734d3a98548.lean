import Init.Data.Rat.Lemmas

namespace Rat

theorem lhs_div_lt_iff_p {a b c : Rat} (hb : 0 < b) : a / b < c ↔ a < b * c := by
  rw [Rat.div_lt_iff hb, Rat.mul_comm]

end Rat
