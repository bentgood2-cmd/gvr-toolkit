import Mathlib.Probability.Distributions.Binomial

open MeasureTheory Set Measure
open scoped NNReal ProbabilityTheory unitInterval ENNReal
namespace ProbabilityTheory
variable {R Ω : Type*} [MeasurableSpace R] [AddMonoidWithOne R] {m : MeasurableSpace Ω}
  {P : Measure Ω} {X : Ω → R} {n : ℕ} {p : I}

theorem lhs_binomial_zero : Bin(0, p) = dirac 0 := by simp [binomial]

end ProbabilityTheory
