import Mathlib.Topology.ContinuousMap.ZeroAtInftyUnitization

open Filter Topology OnePoint ZeroAtInfty
variable {X R S : Type*} [TopologicalSpace X] [R1Space X]
namespace ZeroAtInftyContinuousMap
variable [TopologicalSpace R]

theorem lhs_toOnePoint_zero [Zero R] :
    (0 : C₀(X, R)).toOnePoint = 0 := by
  ext x; induction x using OnePoint.rec <;> simp

end ZeroAtInftyContinuousMap
