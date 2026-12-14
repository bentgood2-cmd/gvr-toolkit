import Mathlib.Basic.NNReal.Defs

open Function
namespace NNReal
noncomputable section
end
variable {r r₁ r₂ : ℝ≥0} {x y : ℝ}
section Actions
end Actions
variable {ι : Type*}
end NNReal
open NNReal
namespace Real
section ToNNReal
end ToNNReal
end Real
open Real
namespace NNReal
section Mul
end Mul
section Pow
end Pow
section Sub
end Sub
section Inv

theorem lhs_lt_inv_iff_mul_lt {r p : ℝ≥0} (h : p ≠ 0) : r < p⁻¹ ↔ r * p < 1 := by
  rw [← mul_lt_mul_iff_right₀ (pos_iff_ne_zero.2 h), mul_inv_cancel₀ h, mul_comm]

end Inv
end NNReal
