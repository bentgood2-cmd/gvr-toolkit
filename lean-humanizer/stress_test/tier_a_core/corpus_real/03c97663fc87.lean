import Init.Data.Int.DivMod.Lemmas

open Nat (succ)
namespace Int

theorem lhs_tdiv_mul_cancel_of_tmod_eq_zero {a b : Int} (H : a.tmod b = 0) : a.tdiv b * b = a := by
  rw [Int.mul_comm, mul_tdiv_cancel_of_tmod_eq_zero H]

end Int
