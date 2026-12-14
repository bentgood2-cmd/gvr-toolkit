import Init.Data.BitVec.Bitblast

set_option linter.missingDocs true
open Nat Bool
namespace Bool
end Bool
namespace BitVec

theorem lhs_srem_zero_of_dvd {x y : BitVec w} (h : y.toInt ∣ x.toInt) :
    x.srem y = 0#w := by
  have := toInt_dvd_toInt_iff (x := x) (y := y)
  by_cases hx : x.msb <;> by_cases hy : y.msb
  <;> simp only [h, hx, reduceIte, hy, false_eq_true, true_iff] at this
  <;> simp [srem, hx, hy, this]

end BitVec
