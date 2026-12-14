import Mathlib.Algebra.Polynomial.FieldDivision

noncomputable section
open AddMonoidAlgebra Polynomial
open scoped Nat
namespace Polynomial
universe u v w y z
variable {R : Type u} {S : Type v} {k : Type y} {A : Type z} {a b : R} {n : ℕ}
section CommRing
variable [CommRing R]
end CommRing
section IsDomain
variable [CommRing R]
variable [NoZeroDivisors R]
section NormalizationMonoid
variable [NormalizationMonoid R]
end NormalizationMonoid
end IsDomain
section DivisionRing
variable [DivisionRing R] {p : R[X]}
end DivisionRing
section SimpleRing
variable [Ring R] [IsSimpleRing R] [Semiring S] [Nontrivial S] {p : R[X]}
end SimpleRing
section Field
variable [Field R] {p q : R[X]}
section normalizedFactors
open UniqueFactorizationMonoid

theorem lhs_mem_normalizedFactors_iff [DecidableEq R] (hq : q ≠ 0) :
    p ∈ normalizedFactors q ↔ Irreducible p ∧ p.Monic ∧ p ∣ q := by
  simp +contextual [mem_normalizedFactors_iff' hq, normalize_eq_self_iff_monic, Irreducible.ne_zero]

end normalizedFactors
end Field
end Polynomial
end
