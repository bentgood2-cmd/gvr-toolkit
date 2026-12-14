import Mathlib.Algebra.Polynomial.Degree.Operations

noncomputable section
open AddMonoidAlgebra Finsupp Finset
open Polynomial
namespace Polynomial
universe u v
variable {R : Type u} {S : Type v} {a b c : R} {n m : ℕ}
section Semiring
variable [Semiring R] [Semiring S] {p q : R[X]}
end Semiring
section Ring
variable [Ring R]
end Ring
section Semiring
variable [Semiring R] {p q : R[X]}
end Semiring
section NontrivialSemiring
variable [Semiring R] [Nontrivial R] {p : R[X]} (n : ℕ)
end NontrivialSemiring
section Ring
variable [Ring R] {p q : R[X]}

theorem lhs_degree_sub_C (hp : 0 < degree p) : degree (p - C a) = degree p := by
  rw [sub_eq_add_neg, ← C_neg, degree_add_C hp]

end Ring
end Polynomial
end
