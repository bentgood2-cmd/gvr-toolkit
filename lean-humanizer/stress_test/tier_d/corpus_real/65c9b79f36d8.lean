import Mathlib.CategoryTheory.Bicategory.Functor.Prelax

namespace CategoryTheory
universe w₁ w₂ w₃ v₁ v₂ v₃ u₁ u₂ u₃
section
variable (B : Type u₁) [Quiver.{v₁} B] [∀ a b : B, Quiver.{w₁} (a ⟶ b)]
variable (C : Type u₂) [Quiver.{v₂} C] [∀ a b : C, Quiver.{w₂} (a ⟶ b)]
variable {D : Type u₃} [Quiver.{v₃} D] [∀ a b : D, Quiver.{w₃} (a ⟶ b)]
variable {B} {C}
namespace PrelaxFunctorStruct
end PrelaxFunctorStruct
end
namespace PrelaxFunctor
variable {B : Type u₁} [Bicategory.{w₁, v₁} B] {C : Type u₂} [Bicategory.{w₂, v₂} C]
variable {D : Type u₃} [Bicategory.{w₃, v₃} D]
variable (F : PrelaxFunctor B C)
section
variable {a b : B}

theorem lhs_map₂_inv {f g : a ⟶ b} (η : f ⟶ g) [IsIso η] : F.map₂ (inv η) = inv (F.map₂ η) := by
  apply IsIso.eq_inv_of_hom_inv_id
  simp [← F.map₂_comp η (inv η)]

end
end PrelaxFunctor
end CategoryTheory
