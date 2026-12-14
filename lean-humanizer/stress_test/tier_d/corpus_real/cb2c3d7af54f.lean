import Mathlib.CategoryTheory.Distributive.Monoidal

universe v v₂ u u₂
noncomputable section
namespace CategoryTheory
open Category MonoidalCategory Limits Iso
variable {C} [Category.{v} C] [MonoidalCategory C] [HasBinaryCoproducts C]
section IsMonoidalLeftDistrib
end IsMonoidalLeftDistrib
namespace Distributive
end Distributive
open Distributive
section IsMonoidalRightDistrib
end IsMonoidalRightDistrib
namespace Distributive
end Distributive

theorem SymmetricCategory.lhs_rightDistrib_of_leftDistrib
    [SymmetricCategory C] [IsMonoidalDistrib C] {X Y Z : C} :
    ∂R X Y Z = (coprod.mapIso (β_ Y X) (β_ Z X)) ≪≫ (∂L X Y Z) ≪≫ (β_ X (Y ⨿ Z)) := by
  ext <;> simp [leftDistrib_hom, rightDistrib_hom]

end CategoryTheory
end
