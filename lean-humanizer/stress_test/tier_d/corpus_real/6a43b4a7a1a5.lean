import Mathlib.RingTheory.Etale.StandardEtale

universe u
open Polynomial
open scoped Bivariate
noncomputable section
variable {R S T : Type*} [CommRing R] [CommRing S] [CommRing T] [Algebra R S] [Algebra R T]
variable (P : StandardEtalePair R)
namespace StandardEtalePair
end StandardEtalePair
variable (P : StandardEtalePresentation R S)
attribute [local simp] Algebra.PreSubmersivePresentation.jacobian_eq_jacobiMatrix_det
  Matrix.det_fin_two Algebra.PreSubmersivePresentation.jacobiMatrix_apply
  Polynomial.Bivariate.pderiv_zero_equivMvPolynomial
  Polynomial.Bivariate.pderiv_one_equivMvPolynomial

theorem StandardEtalePresentation.lhs_toSubmersivePresentation_jacobian :
    P.toSubmersivePresentation.jacobian = aeval P.x P.f.derivative * aeval P.x P.g := by
  simp [StandardEtalePresentation.toSubmersivePresentation]

end
