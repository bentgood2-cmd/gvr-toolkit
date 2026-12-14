import Init.Data.Int.DivMod.Lemmas

open Nat (succ)
namespace Int

theorem lhs_ediv_self {a : Int} (H : a ≠ 0) : a / a = 1 := by
  have := Int.mul_ediv_cancel 1 H; rwa [Int.one_mul] at this

end Int
