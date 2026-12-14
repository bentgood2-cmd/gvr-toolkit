import Init.Data.Dyadic.Basic

set_option linter.missingDocs true
open Nat
namespace Int
end Int
namespace Dyadic

theorem lhs_toRat_neg (x : Dyadic) : toRat (-x) = - toRat x := by
  change x.neg.toRat = _
  cases x
  · rfl
  · simp [Dyadic.neg, Rat.neg_mkRat, Int.neg_shiftLeft, toRat_ofOdd_eq_mkRat]

end Dyadic
