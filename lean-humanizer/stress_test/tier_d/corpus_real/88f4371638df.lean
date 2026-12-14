import Mathlib.RingTheory.Flat.Rank

universe u
open TensorProduct
attribute [local instance] Module.free_of_flat_of_isLocalRing
variable {R S : Type*} [CommRing R] [CommRing S] [Algebra R S]
section
variable [Module.Flat R S] [Module.Finite R S]

theorem PrimeSpectrum.lhs_rankAtStalk_pos_iff_comap_surjective :
    (∀ p, 0 < Module.rankAtStalk (R := R) S p) ↔
      Function.Surjective (PrimeSpectrum.comap <| algebraMap R S) := by
  simp_rw [rankAtStalk_pos_iff_mem_range_comap, ← Set.range_eq_univ,
    Set.eq_univ_iff_forall]

end
