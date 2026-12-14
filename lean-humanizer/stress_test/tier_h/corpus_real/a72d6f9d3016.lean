import Mathlib.RingTheory.Spectrum.Prime.RingHom

universe u v
variable (R : Type u) (S : Type v)
open PrimeSpectrum
namespace PrimeSpectrum
open RingHom
variable {R S} {S' : Type*} [CommSemiring R] [CommSemiring S] [CommSemiring S']
variable (f : R →+* S)
section Pi
variable {ι} (R : ι → Type*) [∀ i, CommSemiring (R i)]
variable [Infinite ι] [∀ i, Nontrivial (R i)]
end Pi
end PrimeSpectrum
section SpecOfSurjective
open Function RingHom
variable [CommRing R] [CommRing S]
variable (f : R →+* S)
variable {R}

theorem lhs_range_comap_of_surjective (hf : Surjective f) :
    Set.range (comap f) = zeroLocus (ker f) := by
  rw [← Set.image_univ]
  convert! image_comap_zeroLocus_eq_zeroLocus_comap _ _ hf _
  rw [zeroLocus_bot]

end SpecOfSurjective
