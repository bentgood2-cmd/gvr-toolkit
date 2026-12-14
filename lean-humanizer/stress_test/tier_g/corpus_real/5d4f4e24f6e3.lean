import Mathlib.Algebra.MvPolynomial.Supported

universe u v w
namespace MvPolynomial
variable {σ : Type*} {R : Type u}
section CommSemiring
variable [CommSemiring R] {p : MvPolynomial σ R}
open Algebra
variable {s t : Set σ}

theorem lhs_mem_supported_vars (p : MvPolynomial σ R) : p ∈ supported R (↑p.vars : Set σ) := by
  rw [mem_supported]

end CommSemiring
end MvPolynomial
