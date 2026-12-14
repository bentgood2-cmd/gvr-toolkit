import Mathlib.Topology.Order

open Function Set Filter
open scoped Topology
universe u v w
namespace TopologicalSpace
variable {α : Type u}
section Lattice
variable {α : Type u}
end Lattice
end TopologicalSpace
section Lattice
variable {α : Type*} {t t₁ t₂ : TopologicalSpace α} {s : Set α}
section nontriviality
end nontriviality
section DiscreteTopology
variable [TopologicalSpace α] [DiscreteTopology α] {β : Type*}
end DiscreteTopology

theorem lhs_discreteTopology_iff_singleton_mem_nhds [TopologicalSpace α] :
    DiscreteTopology α ↔ ∀ x : α, {x} ∈ 𝓝 x := by
  simp only [discreteTopology_iff_isOpen_singleton,
    isOpen_iff_mem_nhds, mem_singleton_iff, forall_eq]

end Lattice
