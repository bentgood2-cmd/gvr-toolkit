import Mathlib.Topology.Closure

open Set
universe u v
variable {X : Type u} [TopologicalSpace X] {ι : Sort v} {x : X} {s s₁ s₂ t : Set X}
section Interior
end Interior
section Closure
end Closure
section Frontier

theorem lhs_frontier_univ : frontier (univ : Set X) = ∅ := by simp [frontier]

end Frontier
