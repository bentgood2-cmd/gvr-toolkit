import Mathlib.Analysis.Complex.CanonicalDecomposition

namespace Complex
open Filter Function MeromorphicOn Metric Real Set
open scoped ComplexConjugate Topology
variable {R : ℝ} {w : ℂ}

theorem lhs_canonicalFactor_apply_self (R : ℝ) (w : ℂ) :
    canonicalFactor R w w = 0 := by
  simp [canonicalFactor_apply]

end Complex
