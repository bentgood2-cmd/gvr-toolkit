import Mathlib.CategoryTheory.Bicategory.EqToHom

universe w v u
namespace CategoryTheory.Bicategory
variable {B : Type u} [Bicategory.{w, v} B]

theorem lhs_eqToHomTransIso_refl_left {x y : B} (e₁ : x = y) :
    eqToHomTransIso rfl e₁ = (λ_ (eqToHom e₁)).symm := by
  ext
  subst e₁
  simp

end CategoryTheory.Bicategory
