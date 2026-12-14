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

theorem lhs_one_add_tan_sq_mul_cos_sq_eq_one {x : ℂ} (h : cos x ≠ 0) :
    (1 + tan x ^ 2) * cos x ^ 2 = 1 := by
  conv_rhs => rw [← sin_sq_add_cos_sq x, ← tan_mul_cos h]
  ring

end Complex
