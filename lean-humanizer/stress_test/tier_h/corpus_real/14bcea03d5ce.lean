import Mathlib.AlgebraicTopology.ModelCategory.CategoryWithCofibrations

universe v u
namespace HomotopicalAlgebra
open CategoryTheory
variable (C : Type u) [Category.{v} C]
variable {X Y : C} (f : X ⟶ Y)
section Fib
variable [CategoryWithFibrations C]
variable {C}
end Fib
section Cof
variable [CategoryWithCofibrations C]
variable {C}
end Cof
section W
variable [CategoryWithWeakEquivalences C]
variable {C}
end W
section TrivFib
variable [CategoryWithFibrations C] [CategoryWithWeakEquivalences C]
variable {C}
end TrivFib
section TrivCof
variable [CategoryWithCofibrations C] [CategoryWithWeakEquivalences C]
variable {C}
end TrivCof
section
variable [CategoryWithCofibrations C]
variable {C}

theorem lhs_cofibration_unop_iff {X Y : Cᵒᵖ} (f : X ⟶ Y) :
    Cofibration f.unop ↔ Fibration f := by
  simp [cofibration_iff, fibration_iff, cofibrations_eq_unop]

end
end HomotopicalAlgebra
