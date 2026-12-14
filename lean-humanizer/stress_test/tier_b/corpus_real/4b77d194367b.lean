import Mathlib.Algebra.CubicDiscriminant

open scoped Finset
noncomputable section
namespace Cubic
open Polynomial
variable {R S F K : Type*}
section Basic
variable {P Q : Cubic R} {a b c d : R} [Semiring R]
section Coeff
end Coeff
section Degree
end Degree
section Map
variable [Semiring S] {φ : R →+* S}
end Map
end Basic
section Roots
open Multiset
section Extension
variable {P : Cubic R} [CommRing R] [CommRing S] {φ : R →+* S}
end Extension
variable {P : Cubic F} [Field F] [Field K] {φ : F →+* K} {x y z : K}
section Split

theorem lhs_splits_iff_card_roots (ha : P.a ≠ 0) :
    Splits (P.toPoly.map φ) ↔ (map φ P).roots.card = 3 := by
  replace ha : (map φ P).a ≠ 0 := (map_ne_zero φ).mpr ha
  rw [roots, ← map_toPoly, Polynomial.splits_iff_card_roots,
    ← ((degree_eq_iff_natDegree_eq <| ne_zero_of_a_ne_zero ha).1 <| degree_of_a_ne_zero ha : _ = 3)]

end Split
end Roots
end Cubic
end
