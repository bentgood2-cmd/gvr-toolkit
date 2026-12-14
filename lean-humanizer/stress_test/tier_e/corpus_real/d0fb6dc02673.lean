import Mathlib.Topology.UniformSpace.Closeds

open Topology
open scoped Uniformity Filter
variable {α β γ : Type*}
section hausdorffEntourage
open SetRel
end hausdorffEntourage
variable [UniformSpace α] [UniformSpace β] [UniformSpace γ]
attribute [local instance] UniformSpace.hausdorff
namespace UniformSpace.hausdorff

theorem lhs_uniformContinuous_closure : UniformContinuous (closure (X := α)) := by
  simp_rw [UniformContinuous, (𝓤 α).basis_sets.uniformity_hausdorff.tendsto_iff
    (𝓤 α).basis_sets.uniformity_hausdorff, Function.comp_id, mem_hausdorffEntourage]
  intro U hU
  obtain ⟨V : SetRel α α, hV, hVU⟩ := comp_mem_uniformity_sets hU
  refine ⟨V, hV, fun ⟨s, t⟩ ⟨hst, hts⟩ => ?_⟩
  simp only at *
  constructor
  · grw [closure_subset_preimage hV s, hst, ← subset_closure, ← hVU, SetRel.preimage_comp]
  · grw [closure_subset_image hV t, hts, ← subset_closure, ← hVU, SetRel.image_comp]

end UniformSpace.hausdorff
