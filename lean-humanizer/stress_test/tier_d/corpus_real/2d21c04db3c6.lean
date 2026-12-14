import Mathlib.CategoryTheory.Monoidal.Grp

universe v₁ v₂ v₃ u₁ u₂ u₃ u
open CategoryTheory Category Limits MonoidalCategory CartesianMonoidalCategory Mon MonObj
namespace CategoryTheory
variable {C : Type u₁} [Category.{v₁} C] [CartesianMonoidalCategory.{v₁} C]
namespace MonObj
end MonObj
namespace GrpObj
end GrpObj
namespace Grp
end Grp
namespace GrpObj
variable {G X : C} [GrpObj G]
variable {A : C} {B : C}

theorem lhs_toMonObj_injective {X : C} :
    Function.Injective (@GrpObj.toMonObj C ‹_› ‹_› X) := by
  intro h₁ h₂ e
  suffices h₁.inv = h₂.inv by cases h₁; congr!
  apply lift_left_mul_ext (𝟙 _)
  rw [left_inv]
  convert @left_inv _ _ _ _ h₁ using 2
  exacts [congr(($e.symm).mul), congr(($e.symm).one)]

end GrpObj
end CategoryTheory
