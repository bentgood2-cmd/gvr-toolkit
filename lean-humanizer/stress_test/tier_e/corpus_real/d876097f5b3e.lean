import Mathlib.Algebra.Group.Int.Even

open Nat
namespace Int
variable {m n : ℤ}

theorem lhs_emod_two_ne_one : ¬n % 2 = 1 ↔ n % 2 = 0 := by grind

end Int
