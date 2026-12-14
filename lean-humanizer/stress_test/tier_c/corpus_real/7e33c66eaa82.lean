import Mathlib.Topology.ClusterPt

set_option doc.verso true
set_option doc.verso.suggestions false
open Set Filter
open scoped Topology
universe u v w
variable {X : Type u} [TopologicalSpace X] {Y : Type v} {ι : Sort w} {α β : Type*}
  {x : X} {s s₁ s₂ t : Set X}

theorem ClusterPt.lhs_of_le_nhds {f : Filter X} (H : f ≤ 𝓝 x) [NeBot f] : ClusterPt x f := by
  rwa [ClusterPt, inf_eq_right.mpr H]

