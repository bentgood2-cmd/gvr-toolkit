import Mathlib.Order.Category.PartOrdEmb

open CategoryTheory Limits
universe u
namespace PartOrdEmb

theorem lhs_comp_apply {X Y Z : PartOrdEmb} (f : X ⟶ Y) (g : Y ⟶ Z) (x : X) :
    (f ≫ g) x = g (f x) := by simp

end PartOrdEmb
