import Mathlib.RingTheory.DividedPowers.SubDPIdeal

open Subtype
namespace DividedPowers
section IsSubDPIdeal
namespace IsSubDPIdeal
variable {A : Type*} [CommSemiring A] {I : Ideal A} (hI : DividedPowers I)
open Ideal
set_option linter.style.whitespace false in -- manual alignment is not recognised
variable {J : Ideal A} (hJ : IsSubDPIdeal hI J) [∀ x, Decidable (x ∈ J)]
end IsSubDPIdeal
open Finset Ideal
variable {A B : Type*} [CommSemiring A] {I : Ideal A} {hI : DividedPowers I} [CommSemiring B]
  {J : Ideal B} {hJ : DividedPowers J}

theorem lhs_span_isSubDPIdeal_iff {S : Set A} (hS : S ⊆ I) :
    IsSubDPIdeal hI (span S) ↔ ∀ {n : ℕ} (_ : n ≠ 0), ∀ s ∈ S, hI.dpow n s ∈ span S := by
  refine ⟨fun hhI n hn s hs ↦ hhI.dpow_mem n hn (subset_span hs), fun hhI ↦ ?_⟩
  -- interesting direction
  have hSI := span_le.mpr hS
  apply IsSubDPIdeal.mk hSI
  intro m hm z hz
  induction hz using Submodule.span_induction generalizing m hm with
  | mem x h => exact hhI hm x h
  | zero =>
      rw [hI.dpow_eval_zero hm]
      exact (span S).zero_mem
  | add x y hxI hyI hx hy =>
      rw [hI.dpow_add' (hSI hxI) (hSI hyI)]
      apply Submodule.sum_mem (span S)
      intro m _
      by_cases hm0 : m = 0
      · exact hm0 ▸ mul_mem_left (span S) _ (hy _ hm)
      · exact mul_mem_right _ (span S) (hx _ hm0)
  | smul a x hxI hx =>
      rw [smul_eq_mul, hI.dpow_mul (hSI hxI)]
      exact mul_mem_left (span S) (a ^ m) (hx m hm)

end IsSubDPIdeal
end DividedPowers
