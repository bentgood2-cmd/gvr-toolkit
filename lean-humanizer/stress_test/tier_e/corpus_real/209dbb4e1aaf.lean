import Mathlib.Analysis.SpecialFunctions.Log.PosLog

open scoped Finset
namespace Real
variable {x y : ℝ}

theorem lhs_abs_posLog_mul_sub_posLog_le_posLog_add_posLog {x y : ℝ} (hx : x ≠ 0) :
    |log⁺ (x * y) - log⁺ y| ≤ log⁺ x + log⁺ x⁻¹ := by
  rw [abs_le]
  constructor
  · grind [posLog_mul (x := x⁻¹) (y := x * y), posLog_nonneg]
  · grind [posLog_mul, posLog_nonneg]

end Real
