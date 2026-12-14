import Mathlib.CategoryTheory.Monoidal.Category

universe v u
open CategoryTheory.Category
open CategoryTheory.Iso
namespace CategoryTheory
namespace MonoidalCategory
end MonoidalCategory
namespace MonoidalCategory
end MonoidalCategory
open MonoidalCategory
namespace MonoidalCategory
variable {C : Type u} [Category.{v} C] [MonoidalCategory C]
variable {W X Y Z : C}
section
end

theorem lhs_tensor_inv_hom_id_p {V W X Y Z : C} (f : V ⟶ W) [IsIso f] (g : X ⟶ Y) (h : Y ⟶ Z) :
    (g ⊗ₘ inv f) ≫ (h ⊗ₘ f) = (g ⊗ₘ 𝟙 W) ≫ (h ⊗ₘ 𝟙 W) := by simp

end MonoidalCategory
end CategoryTheory
