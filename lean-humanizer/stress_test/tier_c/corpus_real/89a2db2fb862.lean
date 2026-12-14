import Mathlib.NumberTheory.LegendreSymbol.QuadraticChar.Basic

section Define
end Define
section quadraticChar
open MulChar
variable {F : Type*} [Field F] [Fintype F] [DecidableEq F]

theorem lhs_quadraticChar_sum_comp_eq_zero_of_odd (hF : ¬IsSquare (-1 : F)) {f : F → F}
    (hf : Function.Odd f) : ∑ x : F, quadraticChar F (f x) = 0 := by
  rw [← quadraticChar_neg_one_iff_not_isSquare] at hF
  suffices quadraticChar F (-1) * ∑ x, quadraticChar F (f x) = ∑ x, quadraticChar F (f x) by grind
  simp_rw [Finset.mul_sum, ← map_mul, neg_one_mul, ← hf.eq]
  exact Equiv.sum_comp (Equiv.neg F) (quadraticChar F ∘ f)

end quadraticChar
