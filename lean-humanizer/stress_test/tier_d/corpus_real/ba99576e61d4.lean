import Mathlib.Topology.MetricSpace.Bounded

open Set Filter Bornology
open scoped ENNReal Uniformity Topology Pointwise
universe u v w
variable {α : Type u} {β : Type v} {ι : Type*}
section UniformSpace
variable [UniformSpace α] [Preorder α] [CompactIccSpace α]
end UniformSpace
namespace Metric
section Bounded
variable {x : α} {s t : Set α} {r : ℝ}
variable [PseudoMetricSpace α]
section CompactIccSpace
variable [Preorder α] [CompactIccSpace α]
end CompactIccSpace
section CompactIccSpace_abs
variable {α : Type*} [AddCommGroup α] [LinearOrder α] [IsOrderedAddMonoid α] [PseudoMetricSpace α]
  [CompactIccSpace α]
end CompactIccSpace_abs
end Bounded
section Diam
variable {s : Set α} {x y z : α}
section PseudoMetricSpace
variable [PseudoMetricSpace α]

theorem lhs_dist_le_diam_of_mem_p (h : ediam s ≠ ⊤) (hx : x ∈ s) (hy : y ∈ s) :
    dist x y ≤ diam s := by
  rw [diam, dist_edist]
  exact ENNReal.toReal_mono h <| edist_le_ediam_of_mem hx hy

end PseudoMetricSpace
end Diam
end Metric
