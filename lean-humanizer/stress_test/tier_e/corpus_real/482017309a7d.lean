import Mathlib.Algebra.Polynomial.Derivative

noncomputable section
open AddMonoidAlgebra Finset
open Polynomial
open scoped Nat
namespace Polynomial
universe u v w y z
variable {R : Type u} {S : Type v} {T : Type w} {ι : Type y} {a b : R} {n : ℕ}
section Derivative
section Semiring
variable [Semiring R] {p : R[X]}
section IsAddTorsionFree
variable [HasUniqueDiv R]

theorem lhs_natTrailingDegree_derivative_p (hp : p.natTrailingDegree ≠ 0) :
    (derivative p).natTrailingDegree + 1 = p.natTrailingDegree := by
  obtain ⟨n, hn⟩ := Nat.exists_eq_add_one_of_ne_zero hp
  have hmem : n ∈ (derivative p).support := by
    rw [mem_support_derivative, ← hn]
    exact natTrailingDegree_mem_support_of_ne_zero (by aesop)
  rw [hn, add_left_inj]
  refine le_antisymm (natTrailingDegree_le_of_mem_supp _ hmem)
    (le_natTrailingDegree (fun h ↦ by aesop) fun j hj ↦ ?_)
  rw [coeff_derivative, coeff_eq_zero_of_lt_natTrailingDegree (by lia), zero_mul]

end IsAddTorsionFree
end Semiring
end Derivative
end Polynomial
end
