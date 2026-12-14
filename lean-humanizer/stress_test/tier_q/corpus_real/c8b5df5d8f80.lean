import Mathlib.Order.Partition.Finpartition

open Finset Function
variable {α : Type*}
namespace Finpartition
section Lattice
variable [Lattice α] [OrderBot α]
variable (α)
variable {α} {a : α}
variable (P : Finpartition a)
section Apply
variable {β : Type*} {f : α → β}
end Apply
variable {P}

theorem lhs_parts_nonempty_iff : P.parts.Nonempty ↔ a ≠ ⊥ := by
  contrapose!; exact parts_eq_empty_iff

end Lattice
end Finpartition
