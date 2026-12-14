import Mathlib.Algebra.Homology.ShortComplex.LeftHomology

namespace CategoryTheory
open Category Limits
namespace ShortComplex
variable {C : Type*} [Category* C] [HasZeroMorphisms C] (S : ShortComplex C)
  {S₁ S₂ S₃ : ShortComplex C}
namespace LeftHomologyData
variable {S}
variable (h : S.LeftHomologyData) {A : C}
variable (S)
end LeftHomologyData
variable {S}
namespace HasLeftHomology
end HasLeftHomology
section
variable (φ : S₁ ⟶ S₂) (h₁ : S₁.LeftHomologyData) (h₂ : S₂.LeftHomologyData)
namespace LeftHomologyMapData
variable {φ h₁ h₂}
variable (S)
end LeftHomologyMapData
end
section
variable (S)
variable [S.HasLeftHomology]
end
section
variable (φ : S₁ ⟶ S₂) (h₁ : S₁.LeftHomologyData) (h₂ : S₂.LeftHomologyData)
end
section
variable [HasLeftHomology S₁] [HasLeftHomology S₂] (φ : S₁ ⟶ S₂)
end
namespace LeftHomologyMapData
variable {φ : S₁ ⟶ S₂} {h₁ : S₁.LeftHomologyData} {h₂ : S₂.LeftHomologyData}
  (γ : LeftHomologyMapData φ h₁ h₂)
end LeftHomologyMapData
variable (S)
variable (S₁ S₂)
variable {S₁ S₂}
variable {S}
namespace LeftHomologyData
variable (h : S.LeftHomologyData) [S.HasLeftHomology]
end LeftHomologyData
namespace LeftHomologyMapData
variable {φ : S₁ ⟶ S₂} {h₁ : S₁.LeftHomologyData} {h₂ : S₂.LeftHomologyData}
  (γ : LeftHomologyMapData φ h₁ h₂)
end LeftHomologyMapData
section
variable (C)
variable [HasKernels C] [HasCokernels C]
end
namespace LeftHomologyData
end LeftHomologyData
namespace LeftHomologyMapData
end LeftHomologyMapData
section
variable (S) (h : LeftHomologyData S) {A : C} (k : A ⟶ S.X₂) (hk : k ≫ S.g = 0)
  [HasLeftHomology S]
section
variable {kf : KernelFork S.g} (hkf : IsLimit kf)
end
variable {S}

theorem LeftHomologyData.lhs_liftCycles_comp_cyclesIso_hom :
    S.liftCycles k hk ≫ h.cyclesIso.hom = h.liftK k hk := by
  simp only [← cancel_mono h.i, assoc, LeftHomologyData.cyclesIso_hom_comp_i,
    liftCycles_i, LeftHomologyData.liftK_i]

end
end ShortComplex
end CategoryTheory
