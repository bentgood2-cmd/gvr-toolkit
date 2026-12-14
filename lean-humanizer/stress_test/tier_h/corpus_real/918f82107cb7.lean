import Mathlib.CategoryTheory.Abelian.Opposite

set_option doc.verso true
set_option doc.verso.suggestions false
noncomputable section
namespace CategoryTheory
open CategoryTheory.Limits
variable (C : Type*) [Category* C] [Abelian C]
section
variable {C}
variable {X Y : C} (f : X ⟶ Y) {A B : Cᵒᵖ} (g : A ⟶ B)

theorem lhs_imageUnopOp_hom_comp_image_ι :
    (imageUnopOp g).hom ≫ image.ι g = (factorThruImage g.unop).op := by
  simp only [← cancel_epi (image.ι g.unop).op, ← Category.assoc, image_ι_op_comp_imageUnopOp_hom,
    ← op_comp, image.fac, Quiver.Hom.op_unop]

end
end CategoryTheory
end
