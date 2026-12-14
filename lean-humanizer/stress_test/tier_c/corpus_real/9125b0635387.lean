import Mathlib.CategoryTheory.Adjunction.Basic

namespace CategoryTheory
open Category CategoryTheory.Functor
universe w v₁ v₂ v₃ u₁ u₂ u₃
variable {C : Type u₁} [Category.{v₁} C] {D : Type u₂} [Category.{v₂} D]
namespace Functor
end Functor
namespace Adjunction
attribute [local simp] Adjunction.homEquiv_unit Adjunction.homEquiv_counit
section
variable {F : C ⥤ D} {G : D ⥤ C} (adj : F ⊣ G)
variable {X' X : C} {Y Y' : D}
end
namespace CoreHomEquiv
variable {F : C ⥤ D} {G : D ⥤ C} (adj : CoreHomEquiv F G) {X' X : C} {Y Y' : D}
end CoreHomEquiv
namespace CoreUnitCounit
end CoreUnitCounit
variable {F : C ⥤ D} {G : D ⥤ C}
attribute [local simp] CoreHomEquivUnitCounit.homEquiv_unit CoreHomEquivUnitCounit.homEquiv_counit

theorem lhs_homEquiv_ofNatIsoRight_apply {F : C ⥤ D} {G H : D ⥤ C} (adj : F ⊣ G) (iso : G ≅ H)
    {X : C} {Y : D} (f : F.obj X ⟶ Y) :
    (ofNatIsoRight adj iso).homEquiv X Y f = adj.homEquiv _ _ f ≫ iso.hom.app _ := by
  simp

end Adjunction
end CategoryTheory
