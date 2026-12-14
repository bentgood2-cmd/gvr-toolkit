import Mathlib.CategoryTheory.Bicategory.EqToHom

universe w v u
namespace CategoryTheory.Bicategory
variable {B : Type u} [Bicategory.{w, v} B]

theorem lhs_congr_whiskerLeft {x y : B} {f f' : x ⟶ y} (h : f = f') {z : B}
    {g g' : y ⟶ z} (η : g ⟶ g') :
      f ◁ η = eqToHom (by rw [h]) ≫ f' ◁ η ≫ eqToHom (by rw [h]) := by
  subst h
  simp

end CategoryTheory.Bicategory
