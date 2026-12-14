import Mathlib.Algebra.Polynomial.Laurent

open Polynomial Function AddMonoidAlgebra Finsupp
noncomputable section
variable {R S : Type*}
open LaurentPolynomial
namespace LaurentPolynomial
section Semiring
variable [Semiring R]
section Support
end Support
section Degrees
section ExactDegrees
end ExactDegrees
section DegreeBounds
end DegreeBounds
end Degrees
end Semiring
section CommSemiring
variable [CommSemiring R] {S : Type*} [CommSemiring S] (f : R →+* S) (x : Sˣ)

theorem lhs_eval₂_C_mul_T_neg_n (r : R) (n : ℕ) : eval₂ f x (C r * T (-n)) = f r * x⁻¹ ^ n := by
  rw [map_mul, eval₂_T_neg_n, eval₂_C]

end CommSemiring
end LaurentPolynomial
end
