import Mathlib.RingTheory.MvPolynomial.MonomialOrder

namespace MonomialOrder
open MvPolynomial
open scoped MonomialOrder nonZeroDivisors
variable {σ : Type*} {m : MonomialOrder σ}
section Semiring
variable {R : Type*} [CommSemiring R]

theorem lhs_degree_prod [NoZeroDivisors R] {ι : Type*} {P : ι → MvPolynomial σ R} {s : Finset ι}
    (H : ∀ i ∈ s, P i ≠ 0) :
    m.degree (∏ i ∈ s, P i) = ∑ i ∈ s, m.degree (P i) := by
  cases subsingleton_or_nontrivial R with
  | inl _ => simp [Subsingleton.elim _ (0 : MvPolynomial σ R)]
  | inr _ =>
    apply m.toSyn.injective
    refine le_antisymm degree_prod_le (m.le_degree ?_)
    simpa [m.coeff_prod_sum_degree, Finset.prod_eq_zero_iff]

end Semiring
end MonomialOrder
