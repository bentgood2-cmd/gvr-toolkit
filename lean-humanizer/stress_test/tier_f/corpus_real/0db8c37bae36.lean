import Mathlib.Algebra.Polynomial.Degree.Lemmas

open AddMonoidAlgebra Finset Polynomial
namespace Polynomial
universe u v w
variable {R : Type u} {S : Type v} {ι : Type w} {a b : R} {m n : ℕ}
section Semiring
variable [Semiring R] {p q : R[X]}
section Degree
open scoped Function -- required for scoped `on` notation
variable [Semiring S]
end Degree
end Semiring
section Ring
variable [Ring R] {p q : R[X]}
end Ring
section NoZeroDivisors
variable [Semiring R] {p q : R[X]} {a : R}
variable [NoZeroDivisors R]

theorem lhs_nextCoeff_C_mul : (C a * p).nextCoeff = a * p.nextCoeff := by
  by_cases h₀ : a = 0 <;> simp [h₀, nextCoeff, natDegree_C_mul]

end NoZeroDivisors
end Polynomial
