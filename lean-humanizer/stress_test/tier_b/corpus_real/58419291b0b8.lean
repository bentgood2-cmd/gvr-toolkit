import Mathlib.Probability.Distributions.Gaussian.Real

open scoped ENNReal NNReal Real Complex
open MeasureTheory
namespace ProbabilityTheory
section GaussianPDF
end GaussianPDF
section GaussianReal
section Transformations
variable {μ : ℝ} {v : ℝ≥0}

theorem lhs_gaussianReal_map_div_const (c : ℝ) :
    (gaussianReal μ v).map (· / c) = gaussianReal (μ / c) (v / .mk (c ^ 2) (sq_nonneg _)) := by
  simp_rw [div_eq_mul_inv]
  convert gaussianReal_map_mul_const c⁻¹ using 2 <;> rw [mul_comm]
  ext; simp

end Transformations
end GaussianReal
end ProbabilityTheory
