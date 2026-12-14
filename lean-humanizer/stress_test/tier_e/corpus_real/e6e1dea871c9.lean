import Mathlib.AlgebraicGeometry.EllipticCurve.Affine.Point

open FractionalIdeal (coeIdeal_mul)
open Ideal hiding map_mul
open Module Polynomial
open scoped nonZeroDivisors Polynomial.Bivariate
universe r s u v w
namespace WeierstrassCurve
variable {R : Type r} {S : Type s} {A F : Type u} {B K : Type v} {L : Type w} [CommRing R]
  [CommRing S] [CommRing A] [CommRing B] [Field F] [Field K] [Field L] {W' : Affine R}
  {W : Affine F}
namespace Affine
namespace CoordinateRing

theorem lhs_degree_norm_ne_one [IsDomain R] (x : W'.CoordinateRing) :
    (Algebra.norm R[X] x).degree ≠ 1 := by
  rcases exists_smul_basis_eq x with ⟨p, q, rfl⟩
  rw [degree_norm_smul_basis]
  rcases p.degree with (_ | _ | _ | _) <;> cases q.degree
  any_goals rintro (_ | _)
  exact (lt_max_of_lt_right <| (cmp_eq_lt_iff ..).mp rfl).ne'

end CoordinateRing
end Affine
end WeierstrassCurve
