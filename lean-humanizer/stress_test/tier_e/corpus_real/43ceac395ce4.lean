import Mathlib.Algebra.Homology.ShortComplex.PreservesHomology

namespace CategoryTheory
open Category Limits
variable {C D : Type*} [Category* C] [Category* D] [HasZeroMorphisms C] [HasZeroMorphisms D]
namespace Functor
variable (F : C ⥤ D)
variable [PreservesZeroMorphisms F]
end Functor
namespace ShortComplex
variable {S S₁ S₂ : ShortComplex C}
namespace LeftHomologyData
variable (h : S.LeftHomologyData) (F : C ⥤ D)
variable [F.PreservesZeroMorphisms]
variable [h.IsPreservedBy F]
end LeftHomologyData
namespace RightHomologyData
variable (h : S.RightHomologyData) (F : C ⥤ D)
variable [F.PreservesZeroMorphisms]
variable [h.IsPreservedBy F]
end RightHomologyData
end ShortComplex
namespace Functor
variable (F : C ⥤ D) [PreservesZeroMorphisms F] (S : ShortComplex C)
variable {S}
end Functor
namespace ShortComplex
variable {S : ShortComplex C} (h₁ : S.LeftHomologyData) (h₂ : S.RightHomologyData)
  (F : C ⥤ D) [F.PreservesZeroMorphisms]
variable (S)
section
variable
  (hl : S.LeftHomologyData) (hr : S.RightHomologyData)
  {S₁ S₂ : ShortComplex C} (φ : S₁ ⟶ S₂)
  (hl₁ : S₁.LeftHomologyData) (hr₁ : S₁.RightHomologyData)
  (hl₂ : S₂.LeftHomologyData) (hr₂ : S₂.RightHomologyData)
  (h₁ : S₁.HomologyData) (h₂ : S₂.HomologyData)
  (F : C ⥤ D) [F.PreservesZeroMorphisms]
namespace LeftHomologyData
variable [hl₁.IsPreservedBy F] [hl₂.IsPreservedBy F]
end LeftHomologyData
namespace RightHomologyData
variable [hr₁.IsPreservedBy F] [hr₂.IsPreservedBy F]
end RightHomologyData
variable {S}

theorem lhs_mapHomologyIso_p_hom_naturality [S₁.HasHomology] [S₂.HasHomology]
    [(S₁.map F).HasHomology] [(S₂.map F).HasHomology]
    [F.PreservesRightHomologyOf S₁] [F.PreservesRightHomologyOf S₂] :
    homologyMap (S₁ := S₁.map F) (S₂ := S₂.map F) (F.mapShortComplex.map φ) ≫
      (S₂.mapHomologyIso' F).hom = (S₁.mapHomologyIso' F).hom ≫ F.map (homologyMap φ) := by
  dsimp only [Iso.trans, Iso.symm, Functor.mapIso, mapHomologyIso']
  simp only [RightHomologyData.map_H, assoc,
    ← RightHomologyData.rightHomologyIso_hom_naturality_assoc _
    ((homologyData S₁).right.map F) ((homologyData S₂).right.map F),
    ← RightHomologyData.map_rightHomologyMap', ← F.map_comp,
    RightHomologyData.rightHomologyIso_inv_naturality _
      (homologyData S₁).right (homologyData S₂).right]

end
end ShortComplex
end CategoryTheory
