import Mathlib.Analysis.SpecialFunctions.Trigonometric.Cotangent

set_option doc.verso true
set_option doc.verso.suggestions false
open Real Complex
open scoped UpperHalfPlane
local notation "ℂ_ℤ" => integerComplement
local notation "ℍₒ" => UpperHalfPlane.upperHalfPlaneSet
section MittagLeffler
open Filter Function
open scoped Topology Nat Complex
variable {x : ℂ} {Z : Set ℂ}

theorem lhs_logDeriv_sin_div_eq_cot (hz : x ∈ ℂ_ℤ) :
    logDeriv (fun t ↦ (Complex.sin (π * t) / (π * t))) x = π * cot (π * x) - 1 / x := by
  have : (fun t ↦ (Complex.sin (π * t) / (π * t))) = fun z ↦
    (Complex.sin ∘ fun t ↦ π * t) z / (π * z) := by simp
  rw [this, logDeriv_fun_div _ (by apply sin_pi_mul_ne_zero hz) ?_
    (DifferentiableAt.comp _ (Complex.differentiableAt_sin) (by fun_prop)) (by fun_prop),
    logDeriv_comp (Complex.differentiableAt_sin) (by fun_prop), Complex.logDeriv_sin,
    deriv_const_mul_id, logDeriv_const_mul, logDeriv_id']
  · ring
  · simp
  · simp only [ne_eq, mul_eq_zero, ofReal_eq_zero, not_or]
    exact ⟨Real.pi_ne_zero, integerComplement.ne_zero hz⟩

end MittagLeffler
