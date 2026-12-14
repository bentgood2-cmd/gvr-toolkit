import Mathlib.Algebra.Homology.ShortComplex.Preadditive

namespace CategoryTheory
open Category Limits Preadditive
variable {C : Type*} [Category* C] [Preadditive C]
namespace ShortComplex
variable {S₁ S₂ S₃ : ShortComplex C}
attribute [local simp] Hom.comm₁₂ Hom.comm₂₃
section LeftHomology
variable {φ φ' : S₁ ⟶ S₂} {h₁ : S₁.LeftHomologyData} {h₂ : S₂.LeftHomologyData}
namespace LeftHomologyMapData
variable (γ : LeftHomologyMapData φ h₁ h₂) (γ' : LeftHomologyMapData φ' h₁ h₂)
end LeftHomologyMapData
variable (h₁ h₂)
variable (φ φ')
section
variable [S₁.HasLeftHomology] [S₂.HasLeftHomology]
end
end LeftHomology
section RightHomology
variable {φ φ' : S₁ ⟶ S₂} {h₁ : S₁.RightHomologyData} {h₂ : S₂.RightHomologyData}
namespace RightHomologyMapData
variable (γ : RightHomologyMapData φ h₁ h₂) (γ' : RightHomologyMapData φ' h₁ h₂)
end RightHomologyMapData
variable (h₁ h₂)
variable (φ φ')
section
variable [S₁.HasRightHomology] [S₂.HasRightHomology]
end
end RightHomology
section Homology
variable {φ φ' : S₁ ⟶ S₂} {h₁ : S₁.HomologyData} {h₂ : S₂.HomologyData}
namespace HomologyMapData
variable (γ : HomologyMapData φ h₁ h₂) (γ' : HomologyMapData φ' h₁ h₂)
end HomologyMapData
variable (h₁ h₂)
variable (φ φ')
section
variable [S₁.HasHomology] [S₂.HasHomology]
end
end Homology
section Homotopy
variable (φ₁ φ₂ φ₃ φ₄ : S₁ ⟶ S₂)
variable (S₁ S₂)
namespace Homotopy
attribute [local simp] neg_comp
variable {S₁ S₂ φ₁ φ₂ φ₃ φ₄}
variable (φ₁ φ₂)
variable {φ₁ φ₂}
variable (S₁ S₂)
end Homotopy
variable {S₁ S₂}
variable (S₁ S₂)

theorem lhs_rightHomologyMap_nullHomotopic [S₁.HasRightHomology] [S₂.HasRightHomology]
    (h₀ : S₁.X₁ ⟶ S₂.X₁) (h₀_f : h₀ ≫ S₂.f = 0)
    (h₁ : S₁.X₂ ⟶ S₂.X₁) (h₂ : S₁.X₃ ⟶ S₂.X₂) (h₃ : S₁.X₃ ⟶ S₂.X₃) (g_h₃ : S₁.g ≫ h₃ = 0) :
    rightHomologyMap (nullHomotopic _ _ h₀ h₀_f h₁ h₂ h₃ g_h₃) = 0 := by
  apply rightHomologyMap'_nullHomotopic

end Homotopy
end ShortComplex
end CategoryTheory
