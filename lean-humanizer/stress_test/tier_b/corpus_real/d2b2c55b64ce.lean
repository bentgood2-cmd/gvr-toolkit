import Mathlib.Algebra.Homology.Embedding.CochainComplex

open CategoryTheory Category Limits ComplexShape ZeroObject
namespace CochainComplex
variable {C : Type*} [Category* C]
open HomologicalComplex
section HasZeroMorphisms
variable [HasZeroMorphisms C] (K L : CochainComplex C ℤ) (φ : K ⟶ L) (e : K ≅ L)
section
variable [HasZeroObject C] [∀ i, K.HasHomology i] [∀ i, L.HasHomology i]
section
variable {K L}
end
end

theorem lhs_exactAt_of_isGE (n i : ℤ) (hi : i < n := by lia) [K.IsGE n] :
    K.ExactAt i :=
  exactAt_of_isSupported K (embeddingUpIntGE n) i
    (by simpa only [notMem_range_embeddingUpIntGE_iff] using hi)

end HasZeroMorphisms
end CochainComplex
