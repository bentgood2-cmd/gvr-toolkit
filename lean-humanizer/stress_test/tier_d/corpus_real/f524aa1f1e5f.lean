import Mathlib.CategoryTheory.Bicategory.Basic

namespace CategoryTheory
universe w v u
open Category Iso
namespace Bicategory
variable {B : Type u} [Bicategory.{w, v} B] {a b c d e : B}

theorem lhs_whisker_assoc_symm (f : a ⟶ b) {g g' : b ⟶ c} (η : g ⟶ g') (h : c ⟶ d) :
    f ◁ η ▷ h = (α_ f g h).inv ≫ (f ◁ η) ▷ h ≫ (α_ f g' h).hom := by simp

end Bicategory
end CategoryTheory
