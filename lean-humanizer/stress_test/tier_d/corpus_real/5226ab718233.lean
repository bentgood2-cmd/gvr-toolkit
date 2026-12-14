import Mathlib.Topology.EMetricSpace.Diam

open Set
open scoped Uniformity Topology Filter NNReal ENNReal Pointwise
variable {α X : Type*} {s t : Set X} {x y z : X}
namespace Metric
section WeakPseudoEMetricSpace
variable [TopologicalSpace X] [WeakPseudoEMetricSpace X]

theorem lhs_ediam_image_le_iff {d : ℝ≥0∞} {f : α → X} {s : Set α} :
    ediam (f '' s) ≤ d ↔ ∀ x ∈ s, ∀ y ∈ s, edist (f x) (f y) ≤ d := by
  simp only [ediam_le_iff, forall_mem_image]

end WeakPseudoEMetricSpace
end Metric
