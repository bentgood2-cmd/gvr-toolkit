import Mathlib.Algebra.Polynomial.Reverse

namespace Polynomial
open AddMonoidAlgebra Finsupp Finset
open scoped Polynomial
section Semiring
variable {R : Type*} [Semiring R] {f : R[X]}

theorem lhs_reflect_eq_zero_iff {N : ℕ} {f : R[X]} : reflect N (f : R[X]) = 0 ↔ f = 0 := by simp [reflect]

end Semiring
end Polynomial
