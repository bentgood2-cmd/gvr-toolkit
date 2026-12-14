import Mathlib.RingTheory.PolynomialAlgebra

set_option doc.verso true
set_option doc.verso.suggestions false
universe u v w
open Polynomial TensorProduct
open Algebra.TensorProduct (algHomOfLinearMapTensorProduct includeLeft)
noncomputable section
variable (R S A : Type*)
variable [CommSemiring R] [CommSemiring S]
variable [Semiring A] [Algebra R A] [Algebra R S] [Algebra S A] [IsScalarTower R S A]
namespace PolyEquivTensor

theorem lhs_toFunLinear_mul_tmul_mul (a₁ a₂ : A) (p₁ p₂ : R[X]) :
    (toFunLinear R A) ((a₁ * a₂) ⊗ₜ[R] (p₁ * p₂)) =
      (toFunLinear R A) (a₁ ⊗ₜ[R] p₁) * (toFunLinear R A) (a₂ ⊗ₜ[R] p₂) := by
  classical
    simp only [toFunLinear_tmul_apply, toFunBilinear_apply_eq_sum]
    ext k
    simp_rw [coeff_sum, coeff_monomial, Finsupp.single_apply, sum_def, Finset.sum_ite_eq',
      mem_support_iff, Ne]
    conv_rhs => rw [coeff_mul]
    simp_rw [finsetSum_coeff, coeff_monomial, Finsupp.single_apply, Finset.sum_ite_eq',
      mem_support_iff, Ne, mul_ite, mul_zero,
      ite_mul, zero_mul]
    simp_rw [← ite_zero_mul (¬p₁.coeff _ = 0) (a₁ * (algebraMap R A) (p₁.coeff _))]
    simp_rw [← mul_ite_zero (¬p₂.coeff _ = 0) _ (_ * _)]
    simp_rw [toFunLinear_mul_tmul_mul_aux_1, toFunLinear_mul_tmul_mul_aux_2]

end PolyEquivTensor
end
