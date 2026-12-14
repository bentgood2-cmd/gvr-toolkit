import Mathlib.CategoryTheory.Monoidal.Braided.Basic

universe v v₁ v₂ v₃ u u₁ u₂ u₃
namespace CategoryTheory
open Category MonoidalCategory Functor.LaxMonoidal Functor.OplaxMonoidal Functor.Monoidal
open BraidedCategory
namespace BraidedCategory
variable {C : Type u} [Category.{v} C] [MonoidalCategory.{v} C] [BraidedCategory.{v} C]

theorem lhs_braiding_tensor_right_hom (X Y Z : C) :
    (β_ X (Y ⊗ Z)).hom =
      (α_ X Y Z).inv ≫ (β_ X Y).hom ▷ Z ≫ (α_ Y X Z).hom ≫
        Y ◁ (β_ X Z).hom ≫ (α_ Y Z X).inv := by
  apply (cancel_epi (α_ X Y Z).hom).1
  apply (cancel_mono (α_ Y Z X).hom).1
  simp [hexagon_forward]

end BraidedCategory
end CategoryTheory
