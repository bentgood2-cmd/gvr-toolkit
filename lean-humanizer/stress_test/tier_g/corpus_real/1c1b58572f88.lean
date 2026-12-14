import Mathlib.CategoryTheory.Monoidal.Preadditive

set_option doc.verso true
set_option doc.verso.suggestions false
noncomputable section
namespace CategoryTheory
open CategoryTheory.Limits
open CategoryTheory.MonoidalCategory
variable (C : Type*) [Category* C] [Preadditive C] [MonoidalCategory C]
variable {C}
variable [MonoidalPreadditive C]
namespace MonoidalPreadditive
end MonoidalPreadditive
variable [HasFiniteBiproducts C]

theorem lhs_rightDistributor_inv_comp_biproduct_π {J : Type} [Finite J] (f : J → C) (X : C) (j : J) :
    (rightDistributor f X).inv ≫ (biproduct.π _ j ▷ X) = biproduct.π _ j := by
  classical
  cases nonempty_fintype J
  simp [rightDistributor_inv, Preadditive.sum_comp, ← comp_whiskerRight,
    biproduct.ι_π, dite_whiskerRight, comp_dite]

end CategoryTheory
end
