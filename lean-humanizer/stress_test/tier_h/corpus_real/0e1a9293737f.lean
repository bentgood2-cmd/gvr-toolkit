import Mathlib.RingTheory.IntegralClosure.IntegrallyClosed

open scoped nonZeroDivisors Polynomial
open Polynomial
section Iff
variable {R : Type*} [CommRing R]
variable {A B : Type*} [CommRing A] [CommRing B] [Algebra R A] [Algebra R B]
variable (K : Type*) [CommRing K] [Algebra R K] [IsFractionRing R K]
namespace Subring
variable {C : Type*} [SetLike C A] [SubringClass C A] {S : C}

theorem lhs_isIntegrallyClosedIn_iff :
    IsIntegrallyClosedIn S A ↔ ∀ ⦃x : A⦄, IsIntegral S x → x ∈ S := by
  rw [isIntegrallyClosedIn_iff, and_iff_right (FaithfulSMul.algebraMap_injective _ _)]
  congrm ∀ _ _, _ ∈ $Subtype.range_val

end Subring
end Iff
