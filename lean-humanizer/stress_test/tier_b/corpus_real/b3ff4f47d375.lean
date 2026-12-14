import Mathlib.FieldTheory.Differential.Basic

namespace Differential
open algebraMap Polynomial IntermediateField
variable {R : Type*} [Field R] [Differential R] (a b : R)

theorem lhs_logDeriv_algebraMap {F K : Type*} [Field F] [Field K] [Differential F] [Differential K]
    [Algebra F K] [DifferentialAlgebra F K]
    (a : F) : logDeriv (algebraMap F K a) = algebraMap F K (logDeriv a) := by
  unfold logDeriv
  simp [deriv_algebraMap]

end Differential
