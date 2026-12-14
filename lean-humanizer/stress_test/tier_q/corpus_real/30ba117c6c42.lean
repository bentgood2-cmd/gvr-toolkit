import Mathlib.CategoryTheory.LiftingProperties.PushoutProduct

universe v u
namespace CategoryTheory
open Limits MonoidalCategory CategoryTheory.Functor PushoutObjObj
variable {C : Type u} [Category.{v} C]
namespace MonoidalCategory.Arrow
namespace PushoutProduct

theorem lhs_hasLiftingProperty_iff_p [HasPushouts C] [HasPullbacks C]
    [MonoidalCategory C] [MonoidalClosed C] [BraidedCategory C] {X Y Z : Arrow C} :
    HasLiftingProperty (X □ Y).hom Z.hom ↔ HasLiftingProperty X.hom ((.op Y) ⋔ Z).hom := by
  rw [← hasLiftingProperty_iff]
  exact HasLiftingProperty.iff_of_arrow_iso_left (braiding _ _) _

end PushoutProduct
end MonoidalCategory.Arrow
end CategoryTheory
