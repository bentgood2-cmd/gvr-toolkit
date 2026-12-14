import Mathlib.RingTheory.AlgebraicIndependent.TranscendenceBasis

noncomputable section
open Function Set Subalgebra MvPolynomial Algebra
universe u u' v w
variable {ι : Type u} {ι' : Type u'} (R : Type*) {S : Type v} {A : Type w}
variable {x : ι → A} {y : ι' → A}
variable [CommRing R] [CommRing S] [CommRing A]
variable [Algebra R S] [Algebra R A] [Algebra S A] [IsScalarTower R S A]
open AlgebraicIndependent
variable (A)
variable {A}
variable {R}
variable (ι R)
variable {ι R}
namespace AlgebraicIndependent
variable (R A) [FaithfulSMul R A]
section
variable [NoZeroDivisors A]
variable {R A}
end
variable {R A}
open Subsingleton -- brings the Subsingleton.to_noZeroDivisors instance into scope
end AlgebraicIndependent
open Cardinal AlgebraicIndependent
namespace IsTranscendenceBasis
variable [Nontrivial R] [NoZeroDivisors A]
end IsTranscendenceBasis
namespace Algebra.IsAlgebraic
variable (R x) (s : Set A)
variable [NoZeroDivisors A]
variable [FaithfulSMul R A]
end Algebra.IsAlgebraic
namespace AlgebraicIndependent
variable [Nontrivial R] [NoZeroDivisors A]
end AlgebraicIndependent
variable (R S A)
namespace IsTranscendenceBasis
variable {R S} [FaithfulSMul R S] [NoZeroDivisors S] (s : Set ι) (i j : ι) (v : ι → S)

theorem lhs_of_isAlgebraic_adjoin_image_compl
    (H₁ : IsTranscendenceBasis R fun x : {x // x ≠ i} ↦ v x)
    (H₂ : IsAlgebraic (Algebra.adjoin R (v '' {j}ᶜ)) (v j)) :
    IsTranscendenceBasis R fun x : {x // x ≠ j} ↦ v x := by
  obtain rfl | ne := eq_or_ne j i
  · exact H₁
  have := H₁.of_isAlgebraic_adjoin_insert_sdiff {i}ᶜ i j v (.inr ne)
  rw [compl_eq_univ_sdiff, insert_sdiff_self_of_mem (mem_univ _), ← compl_eq_univ_sdiff] at this
  exact this H₂

end IsTranscendenceBasis
end
