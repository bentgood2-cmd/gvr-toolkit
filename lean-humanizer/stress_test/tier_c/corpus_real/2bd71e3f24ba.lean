import Mathlib.CategoryTheory.Abelian.NonPreadditive

noncomputable section
open CategoryTheory
open CategoryTheory.Limits
namespace CategoryTheory
section
universe v u
variable (C : Type u) [Category.{v} C]
end
end CategoryTheory
open CategoryTheory
universe v u
variable {C : Type u} [Category.{v} C] [NonPreadditiveAbelian C]
namespace CategoryTheory.NonPreadditiveAbelian
section Factor
variable {P Q : C} (f : P ⟶ Q)
end Factor
section CokernelOfKernel
variable {X Y : C} {f : X ⟶ Y}
end CokernelOfKernel
section
end

theorem lhs_lift_map {X Y : C} (f : X ⟶ Y) :
    prod.lift (𝟙 X) 0 ≫ Limits.prod.map f f = f ≫ prod.lift (𝟙 Y) 0 := by simp

end CategoryTheory.NonPreadditiveAbelian
end
