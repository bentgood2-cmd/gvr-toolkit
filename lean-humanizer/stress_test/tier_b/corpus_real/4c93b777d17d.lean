import Mathlib.Algebra.Homology.ShortComplex.HomologicalComplex

open CategoryTheory Category Limits
universe w₁ w₂
namespace HomologicalComplex
variable (C : Type*) [Category* C] [HasZeroMorphisms C] {ι : Type*} (c : ComplexShape ι)
variable {C c}
variable (K L M : HomologicalComplex C c) (φ : K ⟶ L) (iso : K ≅ L) (ψ : L ⟶ M) (i j k : ι)
section
variable [K.HasHomology i]
variable {i}
variable (i)
end
section
variable [K.HasHomology i]
end
variable {i}
section
variable [K.HasHomology i]
end
variable (i)
section
variable [K.HasHomology i]
variable {i}
variable (i)
variable {i}
variable (i)
variable {K L M}
variable [L.HasHomology i] [M.HasHomology i]
variable (K)
variable {K}
variable (K L)
variable {K L}
variable {i}
section
variable (C c i)
attribute [local simp] homologyMap_comp cyclesMap_comp opcyclesMap_comp
end
end
section
variable (hj : c.next i = j) (h : K.d i j = 0) [K.HasHomology i]
end
section
variable (hi : c.prev j = i) (h : K.d i j = 0) [K.HasHomology j]
end
section
variable {K L}
end
end HomologicalComplex
namespace ChainComplex
variable {C : Type*} [Category* C] [HasZeroMorphisms C]
  (K L : ChainComplex C ℕ) (φ : K ⟶ L) [K.HasHomology 0]
variable {K L}
end ChainComplex
namespace CochainComplex
variable {C : Type*} [Category* C] [HasZeroMorphisms C]
  (K L : CochainComplex C ℕ) (φ : K ⟶ L) [K.HasHomology 0]
variable {K L}
end CochainComplex
namespace HomologicalComplex
variable {C ι : Type*} [Category* C] [Preadditive C] {c : ComplexShape ι}
  {K L : HomologicalComplex C c}
variable (φ ψ : K ⟶ L) (i : ι) [K.HasHomology i] [L.HasHomology i]
end HomologicalComplex
namespace CochainComplex
variable {C : Type*} [Category* C] [Abelian C]
end CochainComplex
namespace ChainComplex
variable {C : Type*} [Category* C] [Abelian C]
end ChainComplex
namespace HomologicalComplex
variable {C : Type*} [Category* C] [HasZeroMorphisms C] {ι : Type*} {c : ComplexShape ι}
  (K : HomologicalComplex C c)
  (i j k : ι) (hi : c.prev j = i) (hk : c.next j = k)
  [K.HasHomology j] [(K.sc' i j k).HasHomology]

theorem lhs_opcyclesIsoSc_p_inv_fromOpcycles :
    (K.opcyclesIsoSc' i j k hi hk).inv ≫ K.fromOpcycles j k =
      (K.sc' i j k).fromOpcycles := by
  simp only [← cancel_epi (K.sc' i j k).pOpcycles, pOpcycles_opcyclesIsoSc'_inv_assoc,
    p_fromOpcycles, ShortComplex.p_fromOpcycles, shortComplexFunctor'_obj_g]

end HomologicalComplex
