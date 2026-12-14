import Mathlib.RingTheory.ZariskisMainTheorem

variable {R S T : Type*} [CommRing R] [CommRing S] [Algebra R S] [CommRing T] [Algebra R T]
open scoped TensorProduct nonZeroDivisors
open Polynomial
namespace Algebra
end Algebra
section IsStronglyTranscendental
variable (φ : R[X] →ₐ[R] S) (t : S) (p r : R[X])
end IsStronglyTranscendental
namespace Algebra
attribute [local instance] Polynomial.isLocalization Polynomial.algebra
section not_quasiFiniteAt
end not_quasiFiniteAt
section FixedUniverse
universe u
variable {R S : Type u} [CommRing R] [CommRing S] [Algebra R S]
end FixedUniverse

theorem ZariskisMainProperty.lhs_quasiFiniteAt
    [Algebra.FiniteType R S] (p : Ideal S) [p.IsPrime] (H : ZariskisMainProperty R p) :
    Algebra.QuasiFiniteAt R p := by
  obtain ⟨S', hS', r, hrp, H⟩ := H.exists_fg_and_exists_notMem_and_awayMap_bijective _
  have : Module.Finite R S' := ⟨(Submodule.fg_top _).mpr hS'⟩
  have : Algebra.QuasiFinite R (Localization.Away r) :=
    .trans _ S' _
  have : Algebra.QuasiFinite R (Localization.Away r.1) :=
    .of_surjective_algHom (Localization.awayMapₐ S'.val r) H.2
  let f : Localization.Away r.1 →ₐ[S] Localization.AtPrime p :=
    IsLocalization.Away.liftAlgHom r.1 (f := Algebra.ofId _ _) <|
      IsLocalization.map_units (M := p.primeCompl) (Localization.AtPrime p) ⟨r, hrp⟩
  refine .of_forall_exists_mul_mem_range (f.restrictScalars R) fun x ↦ ?_
  obtain ⟨x, ⟨s, hs⟩, rfl⟩ := IsLocalization.exists_mk'_eq p.primeCompl x
  exact ⟨algebraMap _ _ s, by simpa using IsLocalization.map_units _ ⟨s, hs⟩,
    algebraMap _ _ x, by simp⟩

end Algebra
