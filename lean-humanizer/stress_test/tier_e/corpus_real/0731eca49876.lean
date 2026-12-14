import Mathlib.AlgebraicGeometry.EllipticCurve.Affine.Basic

open Polynomial
open scoped Polynomial.Bivariate
universe r s u v
variable {R : Type r}
namespace WeierstrassCurve
variable [CommRing R] {W : Affine R}
  {S : Type s} [CommRing S] {A : Type u} [CommRing A] {B : Type v} [CommRing B]
namespace Affine

theorem lhs_polynomial_ne_zero [Nontrivial R] : W.polynomial ≠ 0 := by
  rw [polynomial_eq]
  exact Cubic.ne_zero_of_b_ne_zero one_ne_zero

end Affine
end WeierstrassCurve
