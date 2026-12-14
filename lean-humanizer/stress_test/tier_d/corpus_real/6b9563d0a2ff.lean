import Mathlib.Topology.Algebra.Algebra

open Algebra Set TopologicalSpace Topology
universe u v w
section TopologicalAlgebra
variable (R : Type*) (A : Type u)
variable [CommSemiring R] [Semiring A] [Algebra R A]
variable [TopologicalSpace R] [TopologicalSpace A]
section
variable [ContinuousSMul R A]

theorem ContinuousLinearMap.lhs_toSpanSingleton_one_eq_algebraMapCLM :
    toSpanSingleton R (M₁ := A) 1 = algebraMapCLM R A := by
  ext; simp

end
end TopologicalAlgebra
