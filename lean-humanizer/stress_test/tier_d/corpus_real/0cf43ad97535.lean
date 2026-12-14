import Mathlib.CategoryTheory.Sites.Over

universe w v' v u' u
namespace CategoryTheory
open Category
variable {C : Type u} [Category.{v} C]
namespace Presieve
end Presieve
namespace Sieve

theorem lhs_overEquiv_functorPullback_map {X Y : C} (f : X ⟶ Y) (U : Over X)
    (S : Sieve ((Over.map f).obj U)) :
    overEquiv U (S.functorPullback (Over.map f)) =
      overEquiv ((Over.map f).obj U) S := by
  ext Z g
  let u : (Over.map f).obj (Over.mk (g ≫ U.hom)) ⟶ Over.mk (g ≫ U.hom ≫ f) :=
    Over.homMk (𝟙 Z) (by simp)
  have heq : (Over.map f).map (Over.homMk (U := Over.mk (g ≫ U.hom)) g rfl) =
      u ≫ Over.homMk (V := (Over.map f).obj U) g rfl := by
    ext
    simp [u]
  have : IsIso u :=
    ⟨Over.homMk (𝟙 Z) (by simp), by ext; simp [u], by ext; simp [u]⟩
  rw [Sieve.overEquiv_iff, Sieve.overEquiv_iff]
  simp [Presieve.functorPullback, heq]

end Sieve
end CategoryTheory
