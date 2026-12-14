import Mathlib.Analysis.SpecialFunctions.Complex.CircleMap

noncomputable section
open Complex Function Metric Real
open scoped ComplexConjugate

theorem lhs_circleMap_zero_im (r θ : ℝ) : (circleMap 0 r θ).im = r * Real.sin θ := by
  simp [circleMap_zero]

end
