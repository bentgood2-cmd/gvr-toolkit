import Mathlib.CategoryTheory.Abelian.SerreClass.Localization

universe v'' v' v u'' u' u
namespace CategoryTheory
open Limits
namespace ObjectProperty
variable {C : Type u} [Category.{v} C] [Abelian C]
  {D : Type u'} [Category.{v'} D]
  (L : C ⥤ D) (P : ObjectProperty C) [P.IsSerreClass]
  {E : Type u''} [Category.{v''} E] [Abelian E]
namespace SerreClassLocalization
variable [L.IsLocalization P.isoModSerre] [Preadditive D] [L.Additive]

theorem lhs_map_eq_zero_iff {X Y : C} (f : X ⟶ Y) :
    L.map f = 0 ↔ P (Abelian.image f) := by
  rw [← L.map_zero, MorphismProperty.map_eq_iff_precomp L P.isoModSerre]
  simp [← exists_isoModSerre_comp_eq_zero_iff P]

end SerreClassLocalization
end ObjectProperty
end CategoryTheory
