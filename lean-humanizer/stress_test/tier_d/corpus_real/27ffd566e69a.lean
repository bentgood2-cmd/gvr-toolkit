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
end Sum
end Semiring
section Ring
variable [Ring R] {a b : R}
variable [MulSemiringAction (Multiplicative ℕ) R]
end Ring
section NontrivialSemiring
variable [Semiring R] [Nontrivial R]
end NontrivialSemiring
section erase
variable [Semiring R]

theorem lhs_erase_ne (p : SkewPolynomial R) {n i : ℕ} (h : i ≠ n) :
    coeff (p.erase n) i = coeff p i := by
  simp [coeff_erase, h]

end erase
end SkewPolynomial
end
