import Mathlib.RingTheory.Polynomial.Basic

noncomputable section
open Polynomial
open Finset
universe u v w
variable {R : Type u} {S : Type*}
namespace Polynomial
section Semiring
variable [Semiring R]
variable (R)
variable {R}
end Semiring
section Ring
variable [Ring R]
variable [Semiring S] {f : R →+* S} {x : S}
end Ring
end Polynomial
namespace Ideal
open Polynomial
section Semiring
variable [Semiring R]
variable {I : Ideal R[X]}
variable (I)
end Semiring
section CommSemiring
variable [CommSemiring R] [Semiring S]
variable (I : Ideal R[X])
section leadingCoeff

theorem lhs_leadingCoeff_top : (⊤ : Ideal R[X]).leadingCoeff = ⊤ := by simp [← map_top C]

end leadingCoeff
end CommSemiring
end Ideal
end
