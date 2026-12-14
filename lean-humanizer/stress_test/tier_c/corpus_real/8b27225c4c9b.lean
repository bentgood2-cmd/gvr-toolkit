import Mathlib.Topology.Sets.VietorisTopology

open Set Topology
variable {α β γ : Type*} [TopologicalSpace α] [TopologicalSpace β] [TopologicalSpace γ] {f : α → β}
namespace TopologicalSpace
attribute [local instance] TopologicalSpace.vietoris
namespace vietoris
end vietoris
namespace Compacts
end Compacts
namespace NonemptyCompacts

theorem lhs_closure_finite_subsets (s : Set α) :
    closure {K : NonemptyCompacts α | (K : Set α).Finite ∧ ↑K ⊆ s} =
      {K : NonemptyCompacts α | ↑K ⊆ closure s} := by
  simpa [isOpenEmbedding_toCompacts.isOpenMap.preimage_closure_eq_closure_preimage
    continuous_toCompacts] using congr(toCompacts ⁻¹' $(Compacts.closure_finite_subsets s))

end NonemptyCompacts
end TopologicalSpace
