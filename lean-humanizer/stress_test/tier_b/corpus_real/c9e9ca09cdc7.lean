import Mathlib.Analysis.Complex.Trigonometric

open Finset
open scoped ComplexConjugate
namespace Complex
noncomputable section
end
end Complex
namespace Real
open Complex
noncomputable section
end
end Real
namespace Complex
variable (x y : ℂ)

theorem lhs_cos_conj : cos (conj x) = conj (cos x) := by
  rw [← cosh_mul_I, ← conj_neg_I, ← map_mul, ← cosh_mul_I, cosh_conj, mul_neg, cosh_neg]

end Complex
