import Mathlib.Algebra.SkewPolynomial.Basic

noncomputable section
open Function Multiplicative SkewMonoidAlgebra
namespace SkewPolynomial
variable {R : Type*} {m n : ℕ}
section Semiring
variable [Semiring R] {p q : SkewPolynomial R}
variable {S : Type*}
section Monomial
variable (n)
end Monomial
section phi
variable [MulSemiringAction (Multiplicative ℕ) R]
end phi
section Constant
variable {a b : R}
section RingHom
variable [MulSemiringAction (Multiplicative ℕ) R]
end RingHom
end Constant
section Variable
variable [MulSemiringAction (Multiplicative ℕ) R]
end Variable
section Coefficient
variable {a b : R}
end Coefficient
section Support
open Finset
end Support
variable {a b : R}
section Sum
variable {S : Type*} [AddCommMonoid S]

theorem lhs_sum_eq_of_subset {p : SkewPolynomial R} (f : ℕ → R → S) (hf : ∀ i, f i 0 = 0) {s : Finset ℕ}
    (hs : p.support ⊆ s) : p.sum f = ∑ n ∈ s, f n (p.coeff n) := by
  rw [sum_def , Finset.sum_subset hs]
  intro _ _ hx
  simp only [mem_support_iff, ne_eq, not_not] at hx
  simp [hx, hf]

end Sum
end Semiring
end SkewPolynomial
end
