import Mathlib.CategoryTheory.Monoidal.Mon

universe w v₁ v₂ v₃ u₁ u₂ u₃ u
open Function CategoryTheory MonoidalCategory Functor.LaxMonoidal Functor.OplaxMonoidal
namespace CategoryTheory
variable {C : Type u₁} [Category.{v₁} C] [MonoidalCategory.{v₁} C]
namespace AddMonObj
variable {M : C} [MonObj M]
end AddMonObj
namespace MonObj
variable {M X Y : C} [MonObj M]
end MonObj
open scoped MonObj
namespace Mathlib.Tactic.MonTauto
variable {C : Type u₁} [Category.{v₁} C] [MonoidalCategory C]
  {M W X X₁ X₂ Y Y₁ Y₂ Z Z₁ Z₂ : C} [MonObj M]

theorem lhs_mul_assoc_inv (f : X ⟶ M) :
    (α_ M M X).inv ≫ (μ ⊗ₘ f) ≫ μ = (𝟙 M ⊗ₘ (𝟙 M ⊗ₘ f) ≫ μ) ≫ μ := by simp [tensorHom_def']

end Mathlib.Tactic.MonTauto
end CategoryTheory
