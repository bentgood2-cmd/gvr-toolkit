import Mathlib.Topology.Separation.Hausdorff

open Function Set Filter Topology TopologicalSpace
universe u v
variable {X : Type*} {Y : Type*} [TopologicalSpace X]
section Separation
section limUnder
variable [T2Space X] {f : Filter X}
end limUnder
section
variable (X)
namespace T2Quotient
variable {X}
variable (X)
variable {X}
end T2Quotient
end
variable {Z : Type*} [TopologicalSpace Y] [TopologicalSpace Z]
section SeparatedFinset
end SeparatedFinset

theorem lhs_isIrreducible_iff_singleton [T2Space X] {S : Set X} : IsIrreducible S ↔ ∃ x, S = {x} := by
  rw [IsIrreducible, isPreirreducible_iff_subsingleton,
    exists_eq_singleton_iff_nonempty_subsingleton]

end Separation
