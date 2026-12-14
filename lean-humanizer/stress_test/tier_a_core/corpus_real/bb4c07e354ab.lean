import Init.Data.Int.DivMod.Bootstrap

open Nat (succ)
namespace Int

theorem lhs_ediv_mul_cancel_of_emod_eq_zero {a b : Int} (H : a % b = 0) : a / b * b = a := by
  rw [Int.mul_comm, mul_ediv_cancel_of_emod_eq_zero H]

end Int
