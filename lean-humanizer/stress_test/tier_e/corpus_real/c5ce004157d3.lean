import Mathlib.CategoryTheory.EqToHom

universe v₁ v₂ v₃ u₁ u₂ u₃
namespace CategoryTheory
open Opposite
variable {C : Type u₁} [Category.{v₁} C]
variable {β : Sort*}
variable {D : Type u₂} [Category.{v₂} D]
namespace Functor
section HEq
variable {E : Type u₃} [Category.{v₃} E] {F G : C ⥤ D} {X Y Z : C} {f : X ⟶ Y} {g : Y ⟶ Z}

theorem lhs_map_comp_heq_p (hobj : ∀ X : C, F.obj X = G.obj X)
    (hmap : ∀ {X Y} (f : X ⟶ Y), F.map f ≍ G.map f) :
    F.map (f ≫ g) ≍ G.map (f ≫ g) := by
  rw [Functor.hext hobj fun _ _ => hmap]

end HEq
end Functor
end CategoryTheory
