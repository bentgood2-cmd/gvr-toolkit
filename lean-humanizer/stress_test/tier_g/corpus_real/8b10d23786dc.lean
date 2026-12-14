import Mathlib.Topology.ContinuousMap.T0Sierpinski

open Topology
noncomputable section
namespace TopologicalSpace
variable (X : Type*) [TopologicalSpace X]

theorem lhs_productOfMemOpens_isInducing : IsInducing (productOfMemOpens X) := by
  convert! inducing_iInf_to_pi fun (u : Opens X) (x : X) => x ∈ u
  apply eq_induced_by_maps_to_sierpinski

end TopologicalSpace
end
