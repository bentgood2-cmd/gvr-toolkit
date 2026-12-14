import Mathlib.Algebra.Polynomial.Monic

set_option doc.verso true
set_option doc.verso.suggestions false
noncomputable section
open Finset
open Polynomial
namespace Polynomial
universe u v y
variable {R : Type u} {S : Type v} {a b : R} {m n : ℕ} {ι : Type y}
section Semiring
variable [Semiring R] {p q r : R[X]}
namespace Monic
end Monic
section MonicDegreeEq
variable [Semiring S]
end MonicDegreeEq
end Semiring
section CommSemiring
variable [CommSemiring R] {p : R[X]}
variable [NoZeroDivisors R] {p q : R[X]}
end CommSemiring
section Semiring
variable [Semiring R]
section Injective
open Function
variable [Semiring S] {f : R →+* S}
end Injective
end Semiring
section Ring
variable [Ring R] {p : R[X]}

theorem Monic.lhs_sub_of_left {p q : R[X]} (hp : Monic p) (hpq : degree q < degree p) :
    Monic (p - q) := by
  rw [sub_eq_add_neg]
  apply hp.add_of_left
  rwa [degree_neg]

end Ring
end Polynomial
end
