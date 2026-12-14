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

theorem Filter.EventuallyEq.lhs_mapClusterPt_iff {v : α → X} (h : u =ᶠ[F] v) :
    MapClusterPt x F u ↔ MapClusterPt x F v := by
  simp only [mapClusterPt_def, map_congr h]

end MapClusterPt
