import Mathlib.Data.Matrix.Diagonal

universe u u' v w
variable {l m n : Type*}
variable {R : Type*} {S : Type*} {α : Type v} {β : Type w}
namespace Matrix
section Diagonal
variable [DecidableEq n]

theorem lhs_diagonal_neg [NegZeroClass α] (d : n → α) :
    -diagonal d = diagonal fun i => -d i := by
  ext i j
  by_cases h : i = j <;>
  simp [h]

end Diagonal
end Matrix
