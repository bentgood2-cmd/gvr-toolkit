import Mathlib.CategoryTheory.Limits.Types.Equalizers

universe v u
open CategoryTheory Limits ConcreteCategory
namespace CategoryTheory.Limits.Types
variable {X Y Z : Type u} (f : X ⟶ Y) {g h : Y ⟶ Z} (w : f ≫ g = f ≫ h)
variable (g h)

theorem lhs_equalizerIso_hom_comp_subtype :
    (equalizerIso g h).hom ≫ ↾Subtype.val = equalizer.ι g h := by
  rfl

end CategoryTheory.Limits.Types
