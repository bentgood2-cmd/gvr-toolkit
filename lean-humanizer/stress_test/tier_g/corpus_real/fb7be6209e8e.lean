import Mathlib.Algebra.Lie.Subalgebra

open scoped Pointwise
universe u v w w₁ w₂
section LieSubalgebra
open Set
variable (R : Type u) (L : Type v) [CommRing R] [LieRing L] [LieAlgebra R L]
namespace LieSubalgebra
section
variable {R₁ : Type*} [Semiring R₁]
end
variable {R L}
variable (L' : LieSubalgebra R L)
section LieModule
variable {M : Type w} [AddCommGroup M] [LieRingModule L M]
variable {N : Type w₁} [AddCommGroup N] [LieRingModule L N] [Module R N]
variable [Module R M]
end LieModule
end LieSubalgebra
variable {R L}
variable {L₂ : Type w} [LieRing L₂] [LieAlgebra R L₂]
variable (f : L →ₗ⁅R⁆ L₂)
namespace LieHom
end LieHom
namespace LieSubalgebra
variable (K K' : LieSubalgebra R L) (K₂ : LieSubalgebra R L₂)
section LatticeStructure
variable (R L)
variable {R L K K' f}
section NestedSubalgebras
variable (h : K ≤ K')
end NestedSubalgebras
end LatticeStructure
section LieSpan
variable (R L) (s : Set L)
variable {R L s}

theorem lhs_map_lieSpan :
    (lieSpan R L s).map f = lieSpan R L₂ (f '' s) := by
  refine le_antisymm ?_ (lieSpan_le.mpr <| Set.image_mono subset_lieSpan)
  rw [map_le_iff_le_comap, lieSpan_le]
  change s ⊆ f ⁻¹' (lieSpan R L₂ (f '' s))
  exact image_subset_iff.mp subset_lieSpan

end LieSpan
end LieSubalgebra
end LieSubalgebra
