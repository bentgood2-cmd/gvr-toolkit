import Mathlib.CategoryTheory.Sites.Point.Skyscraper

universe w v' v u' u
namespace CategoryTheory.GrothendieckTopology.Point
open Limits Opposite
variable {C : Type u} [Category.{v} C] {J : GrothendieckTopology C}
  (Φ : Point.{w} J) {A : Type u'} [Category.{v'} A]
  [HasProducts.{w} A]
section
variable {P Q : Cᵒᵖ ⥤ A} {M N : A} [HasColimitsOfSize.{w, w} A]

theorem lhs_toPresheafFiber_skyscraperPresheafHomEquiv_symm
    (g : P ⟶ Φ.skyscraperPresheaf M) (X : C) (x : Φ.fiber.obj X) :
    Φ.toPresheafFiber X x P ≫ Φ.skyscraperPresheafHomEquiv.symm g =
      g.app (op X) ≫ Pi.π _ x := by
  simp [skyscraperPresheafHomEquiv_symm_apply]

end
end CategoryTheory.GrothendieckTopology.Point
