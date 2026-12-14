import Mathlib.RingTheory.Ideal.GoingUp

open Polynomial Submodule
open scoped Pointwise
namespace Ideal
section
variable {R : Type*} [CommRing R]
variable {S : Type*} [CommRing S] {f : R →+* S} {I : Ideal S}
end
section IsDomain
variable {R : Type*} [CommRing R]
variable {S : Type*} [CommRing S] {f : R →+* S} {I J : Ideal S}
variable [Algebra R S]
section IsIntegral
variable {A : Type*} [CommRing A] [Algebra R A] [Algebra.IsIntegral R A]
variable [IsDomain A]
end IsIntegral
section
variable [IsDomain S]

theorem lhs_exists_ideal_over_prime_of_isIntegral_of_isDomain [Algebra.IsIntegral R S] (P : Ideal R)
    [IsPrime P] (hP : RingHom.ker (algebraMap R S) ≤ P) :
    ∃ Q : Ideal S, IsPrime Q ∧ Q.under R = P := by
  have hP0 : (0 : S) ∉ Algebra.algebraMapSubmonoid S P.primeCompl := by
    rintro ⟨x, ⟨hx, x0⟩⟩
    exact absurd (hP x0) hx
  let Rₚ := Localization P.primeCompl
  let Sₚ := Localization (Algebra.algebraMapSubmonoid S P.primeCompl)
  let : IsDomain (Localization (Algebra.algebraMapSubmonoid S P.primeCompl)) :=
    IsLocalization.isDomain_localization (le_nonZeroDivisors_of_noZeroDivisors hP0)
  obtain ⟨Qₚ : Ideal Sₚ, Qₚ_maximal⟩ := exists_maximal Sₚ
  have : Algebra.IsIntegral Rₚ Sₚ := ⟨isIntegral_localization⟩
  have Qₚ_max : IsMaximal (Qₚ.under Rₚ) := isMaximal_under_of_isIntegral_of_isMaximal Qₚ
  refine ⟨Qₚ.under S, ⟨inferInstance, ?_⟩⟩
  convert Localization.AtPrime.under_maximalIdeal (I := P)
  rw [under_under, ← IsLocalRing.eq_maximalIdeal Qₚ_max, under_under]

end
end IsDomain
end Ideal
