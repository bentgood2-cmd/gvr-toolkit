import Mathlib.Topology.UniformSpace.Basic

open Set Filter
open scoped Topology SetRel Uniformity
universe u v ua ub uc ud
variable {α : Type ua} {β : Type ub} {γ : Type uc} {δ : Type ud} {ι : Sort*}
section UniformSpace
variable [UniformSpace α]
namespace UniformSpace
end UniformSpace
open UniformSpace
section
variable (α)
end
end UniformSpace
open uniformity
section Constructions
namespace UniformSpace
end UniformSpace
section
variable [UniformSpace α] [UniformSpace β] [UniformSpace γ] {f : α → β} {s t : Set α}
end
section UniformContinuousInfi
end UniformContinuousInfi
section
variable [UniformSpace α]
open Additive Multiplicative
end
namespace MulOpposite
end MulOpposite
section Prod
open UniformSpace

theorem lhs_entourageProd_subset [UniformSpace α] [UniformSpace β]
    {s : Set ((α × β) × α × β)} (h : s ∈ 𝓤 (α × β)) :
    ∃ u ∈ 𝓤 α, ∃ v ∈ 𝓤 β, entourageProd u v ⊆ s := by
  rcases (((𝓤 α).basis_sets.uniformity_prod (𝓤 β).basis_sets).mem_iff' s).1 h with ⟨w, hw⟩
  use w.1, hw.1.1, w.2, hw.1.2, hw.2

end Prod
end Constructions
