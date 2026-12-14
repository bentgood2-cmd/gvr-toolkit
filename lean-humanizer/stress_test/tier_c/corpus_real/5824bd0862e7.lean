import Mathlib.Algebra.Group.Action.Pointwise.Set.Basic

open Function MulOpposite
open scoped Pointwise
variable {F α β γ : Type*}
namespace Set
section Mul
variable {ι : Sort*} [Mul α] {s t u : Set α} {a b : α}

theorem lhs_pair_mul (a b : α) (s : Set α) : {a, b} * s = a • s ∪ b • s := by
  rw [insert_eq, union_mul, singleton_mul, singleton_mul]; rfl

end Mul
end Set
