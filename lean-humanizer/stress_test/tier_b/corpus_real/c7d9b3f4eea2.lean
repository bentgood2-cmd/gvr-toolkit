import Mathlib.Tactic.Determinant.Echelon.Reflection

open Mathlib.Tactic.Matrix
namespace Mathlib.Tactic.Determinant
variable {α : Type*}
section
variable [Zero α] [One α] [Mul α]

theorem lhs_diagProd_zero (k : ℕ) (rows : List (List α)) : diagProd k 0 rows = 1 := by
  rw [diagProd]

end
end Mathlib.Tactic.Determinant
