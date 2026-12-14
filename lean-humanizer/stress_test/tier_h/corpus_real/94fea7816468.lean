import Mathlib.CategoryTheory.Sites.Subcanonical

universe v' v u
namespace CategoryTheory.GrothendieckTopology
open Opposite CategoryTheory.Functor
variable {C : Type u} [Category.{v} C] (J : GrothendieckTopology C) [Subcanonical J]

theorem lhs_yonedaEquiv_yoneda_map {X Y : C} (f : X ⟶ Y) : J.yonedaEquiv (J.yoneda.map f) = f := by
  rw [yonedaEquiv_apply]
  simp

end CategoryTheory.GrothendieckTopology
