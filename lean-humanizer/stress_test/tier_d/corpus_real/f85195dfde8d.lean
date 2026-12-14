import Mathlib.RingTheory.RegularLocalRing.Defs

open IsLocalRing
variable (R : Type*) [CommRing R]
namespace IsRegularLocalRing
end IsRegularLocalRing
section IsRegularRing

theorem IsRegularLocalRing.lhs_of_isRegularRing_of_isLocalRing [IsLocalRing R] [IsRegularRing R] :
    IsRegularLocalRing R := by
  let e : R ≃ₐ[R] (Localization.AtPrime (maximalIdeal R)) :=
    IsLocalization.atUnits R (maximalIdeal R).primeCompl (fun x ↦ by simpa using! fun a ↦ a)
  exact IsRegularLocalRing.of_ringEquiv e.toRingEquiv.symm

end IsRegularRing
