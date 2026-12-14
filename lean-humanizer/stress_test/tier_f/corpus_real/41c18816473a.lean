import Mathlib.Algebra.Homology.ShortComplex.Homology

universe v u
namespace CategoryTheory
open Category Limits
variable {C : Type u} [Category.{v} C] [HasZeroMorphisms C] (S : ShortComplex C)
  {S₁ S₂ S₃ : ShortComplex C}
namespace ShortComplex
variable (φ : S₁ ⟶ S₂) (h₁ : S₁.HomologyData) (h₂ : S₂.HomologyData)
namespace HomologyMapData
variable {φ h₁ h₂}
variable (φ h₁ h₂)
variable {φ h₁ h₂}
end HomologyMapData
namespace HomologyData
variable {S}
end HomologyData
variable {S}
namespace HomologyMapData
end HomologyMapData
variable (S)
variable {S}
variable (S)
variable {S}
namespace HomologyMapData
variable {φ : S₁ ⟶ S₂} {h₁ : S₁.HomologyData} {h₂ : S₂.HomologyData}
  (γ : HomologyMapData φ h₁ h₂)
end HomologyMapData
namespace LeftHomologyMapData
variable {h₁ : S₁.LeftHomologyData} {h₂ : S₂.LeftHomologyData}
  (γ : LeftHomologyMapData φ h₁ h₂) [S₁.HasHomology] [S₂.HasHomology]
end LeftHomologyMapData
namespace RightHomologyMapData
variable {h₁ : S₁.RightHomologyData} {h₂ : S₂.RightHomologyData}
  (γ : RightHomologyMapData φ h₁ h₂) [S₁.HasHomology] [S₂.HasHomology]
end RightHomologyMapData
variable (S)
variable (S₁ S₂)
variable {S₁ S₂}
variable {S}
section
variable (h₁ : S.LeftHomologyData) (h₂ : S.RightHomologyData)
end
variable (S)
variable {S}
namespace HomologyData
end HomologyData
variable (S)
variable {S}
section
variable [S₁.HasHomology] [S₂.HasHomology] (φ : S₁ ⟶ S₂)

theorem lhs_leftHomologyIso_inv_naturality :
    S₁.leftHomologyIso.inv ≫ leftHomologyMap φ =
      homologyMap φ ≫ S₂.leftHomologyIso.inv := by
  simpa only [LeftHomologyData.homologyIso_leftHomologyData, Iso.symm_inv] using!
    LeftHomologyData.leftHomologyIso_hom_naturality φ S₁.leftHomologyData S₂.leftHomologyData

end
end ShortComplex
end CategoryTheory
