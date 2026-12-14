import Mathlib.Topology.CWComplex.Classical.Graph

open Set Graph
namespace Topology
variable {X : Type*} [TopologicalSpace X]
namespace CWComplex.OneSkeletonGraph
variable {C : Set X} [CWComplex C]

theorem lhs_isLink_iff_pair (e : cell C 1) (x y : cell C 0) :
    (OneSkeletonGraph C).IsLink e x y ↔ cellFrontier 1 e = {map 0 x ![], map 0 y ![]} := by
  rw [OneSkeletonGraph_isLink, closedCell_zero_eq_singleton, closedCell_zero_eq_singleton,
    singleton_union]

end CWComplex.OneSkeletonGraph
end Topology
