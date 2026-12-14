import Mathlib.NumberTheory.ModularForms.LevelOne.GradedRing

open UpperHalfPlane ModularForm ModularFormClass EisensteinSeries
open scoped MatrixGroups
namespace ModularForm

theorem lhs_constantCoeff_qExpansionAlgHom_evalE₄E₆ (p : MvPolynomial (Fin 2) ℂ) :
    PowerSeries.constantCoeff (qExpansionAlgHom 1 one_pos one_mem_strictPeriods_SL (evalE₄E₆ p)) =
      MvPolynomial.eval 1 p := by
  -- Both sides are ring homomorphisms in `p`; on `X 0` and `X 1` they are `1`, since `E₄` and `E₆`
  -- have constant term `1`.
  induction p using MvPolynomial.induction_on with
  | C a => simp
  | add p q hp hq => simp [hp, hq]
  | mul_X p i hp =>
    fin_cases i
    · simpa [hp] using congr(MvPolynomial.eval 1 p * $(E_qExpansion_coeff_zero _ ⟨2, rfl⟩))
    · simpa [hp] using congr(MvPolynomial.eval 1 p * $(E_qExpansion_coeff_zero _ ⟨3, rfl⟩))

end ModularForm
