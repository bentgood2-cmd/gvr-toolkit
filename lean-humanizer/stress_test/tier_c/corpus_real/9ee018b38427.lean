import Mathlib.Topology.Closure

open Set
universe u v
variable {X : Type u} [TopologicalSpace X] {ι : Sort v} {x : X} {s s₁ s₂ t : Set X}
section Interior
end Interior
section Closure
end Closure
section Frontier

theorem lhs_frontier_subset_iff_isClosed : frontier s ⊆ s ↔ IsClosed s := by
  rw [frontier, sdiff_subset_iff, union_eq_right.mpr interior_subset, closure_subset_iff_isClosed]

end Frontier
