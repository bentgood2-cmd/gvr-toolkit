import Mathlib.RingTheory.Spectrum.Prime.Topology

open Topology
noncomputable section
universe u v
variable (R : Type u) (S : Type v)
namespace PrimeSpectrum
section CommSemiring
variable [CommSemiring R] [CommSemiring S]
variable {R S}
local notation "Z(" a ")" => zeroLocus (a : Set R)
section Comap
variable (f : R →+* S)
variable (S)
open Function RingHom
end Comap
end CommSemiring
section SpecOfSurjective
open Function RingHom
variable [CommRing R] [CommRing S]
variable (f : R →+* S)
variable {R}
end SpecOfSurjective
section SpecProd
variable {R S} [CommSemiring R] [CommSemiring S]
end SpecProd
section CommSemiring
variable [CommSemiring R] [CommSemiring S]
variable {R S}
section BasicOpen

theorem lhs_basicOpen_mul_le_left (f g : R) : basicOpen (f * g) ≤ basicOpen f := by
  rw [basicOpen_mul f g]
  exact inf_le_left

end BasicOpen
end CommSemiring
end PrimeSpectrum
end
