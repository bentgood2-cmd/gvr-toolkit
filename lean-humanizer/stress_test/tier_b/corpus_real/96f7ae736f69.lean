import Mathlib.Algebra.Lie.OfAssociative

universe u v w w₁ w₂
section OfAssociative
variable {A : Type v} [Ring A]
namespace LieRing
end LieRing
attribute [local instance 100] LieRing.ofAssociativeRing
section AssociativeModule
variable {M : Type w} [AddCommGroup M] [Module A M]
attribute [local instance] LieRingModule.ofAssociativeModule
end AssociativeModule
section LieAlgebra
variable {R : Type u} [CommRing R] [Algebra R A]
attribute [local instance] LieRingModule.ofAssociativeModule
section AssociativeRepresentation
variable {M : Type w} [AddCommGroup M] [Module R M] [Module A M] [IsScalarTower R A M]
end AssociativeRepresentation
namespace AlgHom
variable {B : Type w} {C : Type w₁} [Ring B] [Ring C] [Algebra R B] [Algebra R C]
variable (f : A →ₐ[R] B) (g : B →ₐ[R] C)
end AlgHom
end LieAlgebra
end OfAssociative
attribute [local instance 100] LieRing.ofAssociativeRing
section AdjointAction
variable (R : Type u) (L : Type v) (M : Type w)
variable [CommRing R] [LieRing L] [LieAlgebra R L] [AddCommGroup M] [Module R M]
variable [LieRingModule L M] [LieModule R L M]
section IsFaithful
open Function
namespace LieModule

theorem lhs_toEnd_eq_zero_iff [IsFaithful R L M] {x : L} :
    toEnd R L M x = 0 ↔ x = 0 := by
  rw [← (toEnd R L M).toLinearMap.map_zero]
  exact toEnd_eq_iff R L M

end LieModule
end IsFaithful
end AdjointAction
