import Mathlib.LinearAlgebra.Finsupp.Pi

noncomputable section
open Set LinearMap Submodule
namespace Finsupp
section uniqueLinearEquiv
variable (R : Type*) {α : Type*} (M : Type*)
variable [AddCommMonoid M] [Semiring R] [Module R M]
variable {R M}
end uniqueLinearEquiv
variable {α : Type*} {M : Type*} {R : Type*}
variable [Semiring R] [AddCommMonoid M] [Module R M]
end Finsupp
variable {R M N P : Type*}
variable [Semiring R] [AddCommMonoid M] [Module R M] [AddCommMonoid N] [Module R N]
variable [AddCommMonoid P] [Module R P]
open Finsupp
namespace LinearMap
section prodOfFinsuppNat
open Function
variable (f : P × M →ₗ[R] M)
variable {f}
end prodOfFinsuppNat
variable {α : Type*}
open Finsupp Function
end LinearMap
namespace Finsupp
variable {α : Type*}
end Finsupp
namespace FunOnFinite
section
variable {M : Type*} [AddCommMonoid M] {X Y Z : Type*}
end
section
variable (R M : Type*) [Semiring R] [AddCommMonoid M] [Module R M] {X Y Z : Type*}

theorem lhs_linearMap_id [Finite X] : linearMap R M (_root_.id : X → X) = .id := by
  classical
  aesop

end
end FunOnFinite
end
