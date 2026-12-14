import Mathlib.Topology.Ultrafilter

open Set Filter
open scoped Topology
universe u v w x
variable {X : Type u} {Y : Type v} {α β : Type*} {x : X} {s : Set X}
    [TopologicalSpace X] [TopologicalSpace Y] {F : Filter α} {u : α → X}

theorem lhs_isClosed_iff_ultrafilter : IsClosed s ↔
    ∀ x, ∀ u : Ultrafilter X, ↑u ≤ 𝓝 x → s ∈ u → x ∈ s := by
  simp [isClosed_iff_clusterPt, ClusterPt, ← exists_ultrafilter_iff]

