import Mathlib.CategoryTheory.Bicategory.Functor.Pseudofunctor

namespace CategoryTheory
open Category Bicategory
universe w₁ w₂ w₃ v₁ v₂ v₃ u₁ u₂ u₃
variable {B : Type u₁} [Bicategory.{w₁, v₁} B] {C : Type u₂} [Bicategory.{w₂, v₂} C]
variable {D : Type u₃} [Bicategory.{w₃, v₃} D]
namespace Pseudofunctor
section
open Iso
variable (F : B ⥤ᵖ C)
section
variable (F : B ⥤ᵖ C) {a b : B}

theorem lhs_whiskerLeft_mapId_inv (f : a ⟶ b) : F.map f ◁ (F.mapId b).inv =
    (ρ_ (F.map f)).hom ≫ F.map₂ (ρ_ f).inv ≫ (F.mapComp f (𝟙 b)).hom := by
  simpa using congrArg (·.inv) (F.whiskerLeftIso_mapId f)

end
end
end Pseudofunctor
end CategoryTheory
