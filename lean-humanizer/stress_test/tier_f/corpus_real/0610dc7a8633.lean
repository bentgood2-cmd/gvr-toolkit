import Mathlib.GroupTheory.Perm.Support

open Equiv Finset Function
namespace Equiv.Perm
variable {α : Type*}
section Disjoint
variable {f g h : Perm α}
end Disjoint
section IsSwap
variable [DecidableEq α]
end IsSwap
section support
section Set
variable (p q : Perm α)
end Set
variable [DecidableEq α] [Fintype α] {f g : Perm α}

theorem lhs_coe_support_eq_set_support (f : Perm α) : (f.support : Set α) = { x | f x ≠ x } := by
  ext
  simp

end support
end Equiv.Perm
