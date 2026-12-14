import Mathlib.Algebra.GCDMonoid.FinsetLemmas

set_option doc.verso true
set_option doc.verso.suggestions false
namespace Finset
variable {ι α : Type*} [CommMonoidWithZero α] [NormalizedGCDMonoid α]

theorem lhs_factorization_lcm {f : ι → ℕ} {s : Finset ι} (hf : ∀ k ∈ s, f k ≠ 0) (p : ℕ) :
    (s.lcm f).factorization p = s.sup fun a ↦ (f a).factorization p := by
  classical
  induction s using Finset.induction with
  | empty => simp
  | insert _ _ _ _ => simp_all [lcm_eq_nat_lcm, Nat.factorization_lcm]

end Finset
