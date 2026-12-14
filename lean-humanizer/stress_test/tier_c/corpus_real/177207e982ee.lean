import Mathlib.CategoryTheory.Whiskering

set_option doc.verso true
set_option doc.verso.suggestions false
namespace CategoryTheory
namespace Functor
universe u₁ v₁ u₂ v₂ u₃ v₃ u₄ v₄
section
variable {C : Type u₁} [Category.{v₁} C] {D : Type u₂} [Category.{v₂} D] {E : Type u₃}
  [Category.{v₃} E]
variable (C D E)
variable {C} {D} {E}

theorem lhs_isoWhiskerRight_refl (F : C ⥤ D) (G : D ⥤ E) :
    isoWhiskerRight (Iso.refl F) G = Iso.refl _ := by
  cat_disch

end
end Functor
end CategoryTheory
