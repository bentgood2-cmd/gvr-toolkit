import Mathlib.CategoryTheory.Monoidal.Cartesian.Mon

open CategoryTheory MonoidalCategory Limits Opposite CartesianMonoidalCategory MonObj
namespace CategoryTheory
section SemiCartesianMonoidalCategory
variable {D : Type*} [Category* D] [SemiCartesianMonoidalCategory D]
namespace MonObj
end MonObj
namespace Mon
end Mon
end SemiCartesianMonoidalCategory
universe w v u
variable {C D : Type*} [Category.{v} C] [CartesianMonoidalCategory C]
  [Category.{w} D] [CartesianMonoidalCategory D]
  {M N O X Y : C} [MonObj M] [MonObj N] [MonObj O]
namespace MonObj
variable [BraidedCategory C]
attribute [local simp] tensorObj.one_def tensorObj.mul_def
end MonObj
namespace Mon
variable [BraidedCategory C]
variable {M N N₁ N₂ : Mon C}
end Mon
namespace Functor
variable (F : C ⥤ D) [F.Monoidal]
open scoped Obj
end Functor
section BraidedCategory
variable [BraidedCategory C]
namespace Mon.Hom
variable {M N : Mon C} [IsCommMonObj N.X]
end Mon.Hom
end BraidedCategory

theorem MonObj.lhs_mul_comp (f₁ f₂ : X ⟶ M) (g : M ⟶ N) [IsMonHom g] :
    (f₁ * f₂) ≫ g = f₁ ≫ g * f₂ ≫ g := by simp [Hom.mul_def]

end CategoryTheory
