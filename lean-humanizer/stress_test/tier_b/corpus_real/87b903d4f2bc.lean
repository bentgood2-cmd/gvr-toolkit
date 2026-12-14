import Mathlib.Algebra.Polynomial.Basic

noncomputable section
namespace Polynomial
end Polynomial
open AddMonoidAlgebra Finset Module
open Finsupp hiding single
open Function hiding Commute
namespace Polynomial
universe u
variable {R : Type u} {a b : R} {m n : ℕ}
section Semiring
variable [Semiring R] {p q : R[X]}
section AddMonoidAlgebra
variable (R)
end AddMonoidAlgebra

theorem lhs_toFinsupp_C_mul_X_pow (a : R) (n : ℕ) : (C a * X ^ n).toFinsupp = single n a := by
  rw [C_mul_X_pow_eq_monomial, toFinsupp_monomial]

end Semiring
end Polynomial
end
