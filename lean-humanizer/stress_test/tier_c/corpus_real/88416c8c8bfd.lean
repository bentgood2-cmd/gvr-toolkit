import Mathlib.Topology.ClusterPt

set_option doc.verso true
set_option doc.verso.suggestions false
open Set Filter
open scoped Topology
universe u v w
variable {X : Type u} [TopologicalSpace X] {Y : Type v} {ι : Sort w} {α β : Type*}
  {x : X} {s s₁ s₂ t : Set X}
section MapClusterPt
variable {F : Filter α} {u : α → X} {x : X}
end MapClusterPt

theorem lhs_isClosed_iff_nhds :
    IsClosed s ↔ ∀ x, (∀ U ∈ 𝓝 x, (U ∩ s).Nonempty) → x ∈ s := by
  simp_rw [isClosed_iff_clusterPt, ClusterPt, inf_principal_neBot_iff]

