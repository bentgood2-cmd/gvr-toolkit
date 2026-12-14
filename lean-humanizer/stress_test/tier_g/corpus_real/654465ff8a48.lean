import Mathlib.CategoryTheory.Conj

namespace CategoryTheory
namespace Iso
variable {C : Type*} [Category* C]
variable {X Y : C} (α : X ≅ Y)
end Iso
namespace Functor
variable {C : Type*} [Category* C] {D : Type*} [Category* D] (F : C ⥤ D)

theorem lhs_map_conj {X Y : C} (α : X ≅ Y) (f : End X) :
    F.map (α.conj f).asHom =
      ((F.mapIso α).conj (F.mapEnd X f)).asHom := by
  cat_disch

end Functor
end CategoryTheory
