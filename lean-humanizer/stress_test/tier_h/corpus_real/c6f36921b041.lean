import Mathlib.CategoryTheory.Monoidal.Braided.Opposite

set_option doc.verso true
set_option doc.verso.suggestions false
open CategoryTheory MonoidalCategory BraidedCategory Opposite
variable {C : Type*} [Category* C] [MonoidalCategory C] [BraidedCategory C]
namespace CategoryTheory.BraidedCategory

theorem lhs_unop_tensorμ {C : Type*} [Category* C] [MonoidalCategory C]
    [BraidedCategory C] (X Y W Z : Cᵒᵖ) :
    (tensorμ X W Y Z).unop = tensorμ X.unop Y.unop W.unop Z.unop := by
  simp only [unop_tensorObj, tensorμ, unop_comp, unop_inv_associator, unop_whiskerLeft,
    unop_hom_associator, unop_whiskerRight, unop_hom_braiding, Category.assoc]

end CategoryTheory.BraidedCategory
