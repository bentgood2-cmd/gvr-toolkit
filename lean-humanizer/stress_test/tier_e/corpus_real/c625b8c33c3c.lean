import Mathlib.Analysis.Polynomial.Order

open Real Polynomial
namespace Polynomial
section PolynomialSign
variable {P : ℝ[X]} {x : ℝ}

theorem lhs_zero_le_eval_of_roots_le_of_leadingCoeff_nonneg
    (hroots : ∀ y, P.IsRoot y → y ≤ x) (hlc : 0 ≤ P.leadingCoeff) : 0 ≤ P.eval x := by
  by_cases! hroots' : ∃ y, P.IsRoot y ∧ x ≤ y
  · obtain ⟨y, hroot, hle⟩ := hroots'
    rw [eq_of_le_of_ge hle (hroots y hroot), hroot]
  · exact (zero_lt_eval_of_roots_lt_of_leadingCoeff_nonneg hroots' hlc).le

end PolynomialSign
end Polynomial
