import Mathlib.CategoryTheory.Adjunction.PartialAdjoint

universe v₁ v₂ u₁ u₂
namespace CategoryTheory
namespace Functor
open Category Opposite Limits
section partialLeftAdjoint
variable {C : Type u₁} [Category.{v₁} C] {D : Type u₂} [Category.{v₂} D] (F : D ⥤ C)
variable {F}
end partialLeftAdjoint
section partialRightAdjoint
variable {C : Type u₁} [Category.{v₁} C] {D : Type u₂} [Category.{v₂} D] (F : C ⥤ D)
variable {F}

theorem lhs_isLeftAdjoint_of_rightAdjointObjIsDefined_eq_top
    (h : F.rightAdjointObjIsDefined = ⊤) : F.IsLeftAdjoint := by
  replace h : ∀ X, IsRepresentable (F.op ⋙ yoneda.obj X) := fun X ↦ by
    simp only [← rightAdjointObjIsDefined_iff, h, Pi.top_apply, Prop.top_eq_true]
  exact (Adjunction.adjunctionOfEquivRight
    (fun X Y ↦ (F.op ⋙ yoneda.obj Y).representableBy.homEquiv.symm)
    (fun X Y Y' g f ↦ (RepresentableBy.comp_homEquiv_symm ..).symm)).isLeftAdjoint

end partialRightAdjoint
end Functor
end CategoryTheory
