import Mathlib.CategoryTheory.Limits.Shapes.Biproducts

noncomputable section
universe w w' v u
open CategoryTheory
namespace CategoryTheory.Limits
variable {J : Type w}
universe uC' uC uD' uD
variable {C : Type uC} [Category.{uC'} C] [HasZeroMorphisms C]
variable {D : Type uD} [Category.{uD'} D] [HasZeroMorphisms D]
variable {F : J → C}
namespace Bicones
variable (G : C ⥤ D)
end Bicones
namespace Bicone
attribute [local aesop safe tactic (rule_sets := [CategoryTheory])]
  CategoryTheory.Discrete.discreteCases
attribute [local aesop safe cases (rule_sets := [CategoryTheory])] Eq
attribute [local ext] Bicone.IsBilimit
section Whisker
variable {K : Type w'}
end Whisker
end Bicone
variable (J C)
variable {J}
variable {C}
variable {J : Type w} {K : Type*}
variable {C : Type u} [Category.{v} C] [HasZeroMorphisms C]

theorem biproduct.lhs_lift_map {f g : J → C} [HasBiproduct f] [HasBiproduct g] {P : C}
    (k : ∀ j, P ⟶ f j) (p : ∀ j, f j ⟶ g j) :
    biproduct.lift k ≫ biproduct.map p = biproduct.lift fun j => k j ≫ p j := by
  ext; simp

end CategoryTheory.Limits
end
