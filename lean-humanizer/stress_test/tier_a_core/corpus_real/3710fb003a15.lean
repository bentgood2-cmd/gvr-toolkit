import Init.Data.Int.Lemmas

namespace Int
open Nat

theorem lhs_sub_eq_iff_eq_add_p {b a c : Int} : a - b = c ↔ a = b + c := by
  rw [Int.sub_eq_iff_eq_add, Int.add_comm]

end Int
