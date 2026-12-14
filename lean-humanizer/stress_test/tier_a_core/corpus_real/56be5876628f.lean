import Init.Data.Int.Lemmas

namespace Int
open Nat

theorem lhs_sub_sub (a b c : Int) : a - b - c = a - (b + c) := by
  simp [Int.sub_eq_add_neg, Int.add_assoc, Int.neg_add]

end Int
