import Mathlib.Algebra.Polynomial.Degree.Domain

open Polynomial
namespace Polynomial
universe u v
variable {R : Type u} {S : Type v} {a : R} {n : ℕ}
section Semiring
variable [Semiring R] [NoZeroDivisors R] {p q : R[X]}

theorem lhs_not_dvd_of_natDegree_lt (h0 : q ≠ 0) (hl : q.natDegree < p.natDegree) :
    ¬p ∣ q := by
  by_contra hcontra
  exact h0 (eq_zero_of_dvd_of_natDegree_lt hcontra hl)

end Semiring
end Polynomial
