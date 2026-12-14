import Mathlib.Order.Category.BoolAlg

set_option doc.verso true
set_option doc.verso.suggestions false
open OrderDual Opposite Set
universe u
open CategoryTheory
namespace BoolAlg

theorem lhs_comp_apply {X Y Z : BoolAlg} (f : X ⟶ Y) (g : Y ⟶ Z) (x : X) :
    (f ≫ g) x = g (f x) := by simp

end BoolAlg
