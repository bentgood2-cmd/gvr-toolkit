import Mathlib.Analysis.SpecialFunctions.Trigonometric.Bounds

open Set
namespace Real
variable {x : ℝ}

theorem lhs_abs_sub_sin_le (x : ℝ) : |x - Real.sin x| ≤ |x| ^ 3 / 6 := by
  wlog hx : 0 ≤ x
  · grind [sin_neg]
  · grind [Real.sin_le, abs_of_nonneg, sin_ge_sub_cube]

end Real
