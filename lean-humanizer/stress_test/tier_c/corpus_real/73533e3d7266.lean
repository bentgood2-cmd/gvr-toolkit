import Mathlib.CategoryTheory.Monoidal.Closed.InternalCurrying

universe u v
namespace CategoryTheory
open Category MonoidalCategory
namespace MonoidalClosed
variable {C : Type u} [Category.{v} C] [MonoidalCategory C]

theorem lhs_ihomUncurry_ihomCurry (x y z : C) [Closed x] [Closed y] [Closed (x ⊗ y)] :
    ihomUncurry x y z ≫ ihomCurry x y z = 𝟙 _ := by
  apply uncurry_injective
  apply uncurry_injective
  simp only [uncurry_natural_left, uncurry_uncurry_ihomCurry, Functor.id_obj, uncurry_id_eq_ev]
  rw [associator_inv_naturality_right_assoc, ← dsimp% uncurry_eq, uncurry_ihomUncurry]
  simp
  rfl

end MonoidalClosed
end CategoryTheory
