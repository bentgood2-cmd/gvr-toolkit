import Mathlib.Order.Compare

variable {α β : Type*}
namespace Ordering
end Ordering
open Ordering OrderDual
variable [LinearOrder α] (x y : α)
variable {x y} {β : Type*} [LinearOrder β] {x' y' : β}

theorem lhs_le_iff_le_of_cmp_eq_cmp (h : cmp x y = cmp x' y') : x ≤ y ↔ x' ≤ y' := by
  rw [← not_lt, ← not_lt]
  apply not_congr
  apply lt_iff_lt_of_cmp_eq_cmp
  rwa [cmp_eq_cmp_symm]

