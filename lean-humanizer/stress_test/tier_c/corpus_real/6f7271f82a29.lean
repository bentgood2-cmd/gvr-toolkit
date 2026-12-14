import Mathlib.Probability.Moments.Tilted

open MeasureTheory Real Set
open scoped NNReal ENNReal ProbabilityTheory
variable {Ω : Type*} {mΩ : MeasurableSpace Ω} {μ : Measure Ω} {X : Ω → ℝ} {t : ℝ}
namespace ProbabilityTheory
section Apply
end Apply
section Integral
variable {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]

theorem lhs_integral_tilted_mul_self (ht : t ∈ interior (integrableExpSet X μ)) :
    (μ.tilted (t * X ·))[X] = deriv (cgf X μ) t := by
  simp_rw [integral_tilted_mul_eq_mgf, deriv_cgf ht, ← integral_div, smul_eq_mul]
  congr with ω
  ring

end Integral
end ProbabilityTheory
