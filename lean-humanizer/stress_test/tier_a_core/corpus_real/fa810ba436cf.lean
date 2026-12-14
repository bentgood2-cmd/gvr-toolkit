import Init.Data.Int.Lemmas

namespace Int
open Nat

theorem lhs_mul_zero (a : Int) : a * 0 = 0 := by cases a <;> rfl

end Int
