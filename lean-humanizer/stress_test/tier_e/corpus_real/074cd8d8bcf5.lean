import Mathlib.Analysis.Complex.RealDeriv

section RealDerivOfComplex
open Complex
variable {e : ℂ → ℂ} {e' : ℂ} {z : ℝ}
variable {E : Type*} [NormedAddCommGroup E] [NormedSpace ℂ E]

theorem HasDerivWithinAt.lhs_complexToReal_fderiv {f : ℂ → ℂ} {s : Set ℂ} {f' x : ℂ}
    (h : HasDerivWithinAt f f' s x) : HasFDerivWithinAt f (f' • (1 : ℂ →L[ℝ] ℂ)) s x := by
  simpa only [Complex.restrictScalars_toSpanSingleton] using h.hasFDerivWithinAt.restrictScalars ℝ

end RealDerivOfComplex
