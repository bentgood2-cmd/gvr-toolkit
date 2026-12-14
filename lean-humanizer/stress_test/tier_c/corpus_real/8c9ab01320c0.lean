import Mathlib.Algebra.Polynomial.Degree.Domain

open Polynomial
namespace Polynomial
universe u v
variable {R : Type u} {S : Type v} {a : R} {n : ℕ}
section Semiring
variable [Semiring R] [NoZeroDivisors R] {p q : R[X]}

theorem lhs_natDegree_pow (p : R[X]) (n : ℕ) : natDegree (p ^ n) = n * natDegree p := by
  obtain rfl | hp := eq_or_ne p 0
  · obtain rfl | hn := eq_or_ne n 0 <;> simp [*]
  exact natDegree_pow' <| by
    rw [← leadingCoeff_pow, Ne, leadingCoeff_eq_zero]; exact pow_ne_zero _ hp

end Semiring
end Polynomial
