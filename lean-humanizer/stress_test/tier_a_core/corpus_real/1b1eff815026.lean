import Init.Data.Int.DivMod.Lemmas

open Nat (succ)
namespace Int

theorem lhs_ediv_mul_of_nonneg {x y z : Int} (hy : 0 ≤ y) : x / (y * z) = x / y / z := by
  have := ediv_ediv_of_nonneg (x := x) (y := y) (z := z) hy
  omega

end Int
