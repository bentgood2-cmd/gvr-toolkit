import Mathlib.CategoryTheory.Limits.Types.Products

universe v u
open CategoryTheory
namespace CategoryTheory.Limits.Types
open CategoryTheory.Limits.WalkingPair

theorem lhs_productIso_hom_comp_eval {J : Type v} (F : J → Type (max v u)) (j : J) :
    (productIso.{v, u} F).hom ≫ (↾fun f => f j) = Pi.π F j := by
  rfl

end CategoryTheory.Limits.Types
