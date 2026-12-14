import Mathlib.RingTheory.MvPolynomial.Symmetric.Defs

open Equiv (Perm)
noncomputable section
namespace Multiset
variable {R : Type*} [CommSemiring R]
end Multiset
namespace MvPolynomial
variable {σ τ : Type*} {R S : Type*}
namespace IsSymmetric
section CommSemiring
variable [CommSemiring R] [CommSemiring S] {φ ψ : MvPolynomial σ R}
end CommSemiring
section CommRing
variable [CommRing R] {φ ψ : MvPolynomial σ R}
end CommRing
end IsSymmetric
variable (σ R : Type*) [CommSemiring R] [CommSemiring S] [Fintype σ] [Fintype τ]
section ElementarySymmetric
open Finset

theorem lhs_esymmPart_zero : esymmPart σ R (.indiscrete 0) = 1 := by simp [esymmPart]

end ElementarySymmetric
end MvPolynomial
end
