import Mathlib.Analysis.ODE.Transform

open Function Set Pointwise
variable
  {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
  {γ : ℝ → E} {v : ℝ → E → E} {s : Set ℝ} {t₀ : ℝ}
section Translation

theorem lhs_isIntegralCurve_comp_add {dt : ℝ} :
    IsIntegralCurve (γ ∘ (· + dt)) (v ∘ (· + dt)) ↔ IsIntegralCurve γ v := by
  simp_rw [← isIntegralCurveOn_univ]
  convert isIntegralCurveOn_comp_add
  simp

end Translation
