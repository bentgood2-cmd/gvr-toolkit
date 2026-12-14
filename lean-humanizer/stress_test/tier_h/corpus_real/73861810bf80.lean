import Mathlib.Geometry.RingedSpace.PresheafedSpace

open Opposite CategoryTheory CategoryTheory.Category CategoryTheory.Functor TopCat TopologicalSpace
  Topology
variable (C : Type*) [Category* C]
namespace AlgebraicGeometry
variable {C}
namespace PresheafedSpace

theorem lhs_hext {X Y : PresheafedSpace C} (α β : Hom X Y) (w : α.base = β.base) (h : α.c ≍ β.c) :
    α = β := by
  cases α
  cases β
  congr

end PresheafedSpace
end AlgebraicGeometry
