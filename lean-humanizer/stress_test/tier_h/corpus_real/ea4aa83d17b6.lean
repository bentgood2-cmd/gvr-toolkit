import Mathlib.Topology.UniformSpace.Cauchy

universe u v
open Filter Function TopologicalSpace Set UniformSpace
open scoped Topology Uniformity SetRel
variable {α : Type u} {β : Type v} [uniformSpace : UniformSpace α]
namespace DiscreteUniformity
variable [DiscreteUniformity α]
end DiscreteUniformity

theorem Filter.TotallyBounded.lhs_totallyBounded_setOfPred_clusterPt {f : Filter α}
    (h : f.TotallyBounded) :
    TotallyBounded {x | ClusterPt x f} := by
  refine uniformity_hasBasis_closed.totallyBounded_iff.2 fun V hV => ?_
  obtain ⟨t, htf, hst⟩ := h V hV.1
  refine ⟨t, htf, fun x hx => ?_⟩
  rw [← SetRel.preimage_eq_biUnion, id, ← (hV.2.relPreimage_of_finite htf).closure_eq]
  exact hx.mem_closure_of_mem _ hst

