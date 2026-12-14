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
section Fewnomials
open Finset
end Fewnomials
section Update
end Update
end Semiring
section Ring
variable [Ring R]
end Ring
section Semiring
variable [Semiring R]
end Semiring
section DivisionSemiring
variable [DivisionSemiring R]

theorem lhs_nnqsmul_eq_C_mul (q : ℚ≥0) (f : R[X]) : q • f = Polynomial.C (q : R) * f := by
  rw [← NNRat.smul_one_eq_cast, ← Polynomial.smul_C, C_1, smul_one_mul]

end DivisionSemiring
end Polynomial
end
