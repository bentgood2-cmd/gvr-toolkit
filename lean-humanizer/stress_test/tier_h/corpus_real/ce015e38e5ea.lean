import Mathlib.CategoryTheory.Limits.Shapes.IsTerminal

noncomputable section
universe w w' v v₁ v₂ u u₁ u₂
open CategoryTheory Opposite
namespace CategoryTheory.Limits
variable {C : Type u₁} [Category.{v₁} C]
variable (C)
section Univ
variable (X : C) {F₁ : Discrete.{w} PEmpty ⥤ C} {F₂ : Discrete.{w'} PEmpty ⥤ C}
end Univ
section
variable {C}
variable {J : Type u} [Category.{v} J]

theorem IsLimit.lhs_isIso_π_app_of_isInitial {F : J ⥤ C} {c : Cone F} (hc : IsLimit c)
    (X : J) (hX : IsInitial X) :
    IsIso (c.π.app X) := by
  change IsIso (conePointUniqueUpToIso hc (limitOfDiagramInitial hX F)).hom
  infer_instance

end
end CategoryTheory.Limits
end
