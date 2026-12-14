import Mathlib.CategoryTheory.Monoidal.Cartesian.Grp

open CategoryTheory MonoidalCategory Limits Opposite CartesianMonoidalCategory MonObj
namespace CategoryTheory
universe w v u
variable {C : Type u} [Category.{v} C] [CartesianMonoidalCategory C]
  {M G H X Y : C} [MonObj M] [GrpObj G] [GrpObj H]

theorem GrpObj.lhs_η_whiskerRight_commutator : η ▷ G ≫ commutator G = toUnit _ ≫ η := by
  simp [commutator, comp_mul, comp_inv, one_eq_one]

end CategoryTheory
