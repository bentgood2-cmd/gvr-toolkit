import Mathlib.CategoryTheory.Localization.CalculusOfFractions

namespace CategoryTheory
variable {C D : Type*} [Category* C] [Category* D]
open Category
namespace MorphismProperty
namespace LeftFraction
variable (W : MorphismProperty C) {X Y : C}
variable {W}
variable (W)
variable {W}
end LeftFraction
namespace RightFraction
variable (W : MorphismProperty C)
variable {X Y : C}
variable {W}
variable (W)
variable {W}
end RightFraction
variable (W : MorphismProperty C)
variable {W}
namespace LeftFractionRel
end LeftFractionRel
section
variable (W)
variable {W}
namespace LeftFraction
open HasLeftCalculusOfFractions
variable [W.HasLeftCalculusOfFractions]
namespace Localization
end Localization
namespace Localization
variable (W)
variable {W}
section
variable {E : Type*} [Category* E]
namespace StrictUniversalPropertyFixedTarget
variable (W)
variable {W}
end StrictUniversalPropertyFixedTarget
variable (W)
end
end Localization
section
end
end LeftFraction
end
end MorphismProperty
variable (L : C ⥤ D) (W : MorphismProperty C) [L.IsLocalization W]
section
variable [W.HasLeftCalculusOfFractions]

theorem MorphismProperty.LeftFraction.lhs_map_eq_iff
    {X Y : C} (φ ψ : W.LeftFraction X Y) :
    φ.map L (Localization.inverts _ _) = ψ.map L (Localization.inverts _ _) ↔
      LeftFractionRel φ ψ := by
  constructor
  · intro h
    rw [← MorphismProperty.LeftFraction.Localization.map_eq_iff]
    apply map_eq_of_map_eq _ _ _ _ h
  · intro h
    simp only [← Localization.Hom.map_mk _ L (Localization.inverts _ _)]
    congr 1
    exact Quot.sound h

end
end CategoryTheory
