import Mathlib.Analysis.SpecialFunctions.ContinuousFunctionalCalculus.Rpow.IntegralRepresentation

open MeasureTheory Set Filter
open scoped NNReal Topology
namespace Real
section ZeroOne
variable {p t x : ℝ}

theorem lhs_rpowIntegrand₀₁_zero_right : rpowIntegrand₀₁ p t 0 = 0 := by simp [rpowIntegrand₀₁]

end ZeroOne
end Real
