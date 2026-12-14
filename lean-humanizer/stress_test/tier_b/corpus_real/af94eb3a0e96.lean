import Mathlib.Topology.UniformSpace.UniformConvergence

noncomputable section
open Filter Set Uniform
open scoped Topology Uniformity
variable {α β γ ι : Type*} [UniformSpace β]
variable {F : ι → α → β} {f : α → β} {s s' : Set α} {x : α} {p : Filter ι} {p' : Filter α}

theorem lhs_tendsto_prod_filter_iff {c : β} :
    Tendsto ↿F (p ×ˢ p') (𝓝 c) ↔ TendstoUniformlyOnFilter F (fun _ => c) p p' := by
  simp_rw [nhds_eq_comap_uniformity, tendsto_comap_iff]
  rfl

end
