import Mathlib.AlgebraicGeometry.Morphisms.FlatRank

open CategoryTheory Limits TopologicalSpace TensorProduct
universe u
namespace AlgebraicGeometry
noncomputable section
variable {X S Y T : Scheme.{u}} (f : X ⟶ S)

theorem Scheme.Hom.lhs_finrank_SpecMap_algebraMap (R S : Type u) [CommRing R] [CommRing S] [Algebra R S]
    [Module.Finite R S] [Module.Flat R S] (x : PrimeSpectrum R) :
    finrank (Spec.map (CommRingCat.ofHom <| algebraMap R S)) x = Module.rankAtStalk S x := by
  rw [finrank_SpecMap_eq_finrank]
  · simp
  · simpa [RingHom.finite_algebraMap]
  · simpa [RingHom.flat_algebraMap_iff]

end
end AlgebraicGeometry
