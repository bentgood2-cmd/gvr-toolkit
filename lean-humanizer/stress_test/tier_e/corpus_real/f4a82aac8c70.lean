import Mathlib.Algebra.Polynomial.Div

set_option doc.verso true
set_option doc.verso.suggestions false
noncomputable section
open AddMonoidAlgebra Polynomial
open Finset
namespace Polynomial
universe u v w z
variable {R : Type u} {S : Type v} {a b : R} {n : ℕ}
section Semiring
variable [Semiring R]
variable {p q : R[X]}
end Semiring
section Ring
variable [Ring R] {p q : R[X]}
section multiplicity
end multiplicity
end Ring
section CommRing
variable [CommRing R] {p p₁ p₂ q : R[X]}
variable [IsDomain R]

theorem lhs_leadingCoeff_divByMonic_X_sub_C (p : R[X]) (hp : degree p ≠ 0) (a : R) :
    leadingCoeff (p /ₘ (X - C a)) = leadingCoeff p := by
  nontriviality
  rcases hp.lt_or_gt with hd | hd
  · rw [degree_eq_bot.mp <| Nat.WithBot.lt_zero_iff.mp hd, zero_divByMonic]
  refine leadingCoeff_divByMonic_of_monic (monic_X_sub_C a) ?_
  rwa [degree_X_sub_C, Nat.WithBot.one_le_iff_zero_lt]

end CommRing
end Polynomial
end
