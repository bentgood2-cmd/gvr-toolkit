import Mathlib.Analysis.Complex.Exponential

open CauSeq Finset IsAbsoluteValue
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

theorem lhs_exp_neg : exp (-x) = (exp x)⁻¹ := by
  rw [← mul_right_inj' (exp_ne_zero x), ← exp_add]; simp

end Complex
