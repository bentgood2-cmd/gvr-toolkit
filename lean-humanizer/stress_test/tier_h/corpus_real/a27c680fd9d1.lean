import Mathlib.Algebra.Algebra.Subalgebra.Tower

open scoped Pointwise
universe u v w u₁ v₁
variable (R : Type u) (S : Type v) (A : Type w) (B : Type u₁)
namespace Algebra
variable [CommSemiring R] [Semiring A] [Algebra R A]
variable {A}
end Algebra
namespace IsScalarTower
section Semiring
variable [CommSemiring R] [CommSemiring S] [Semiring A]
variable [Algebra R S] [Algebra S A]
variable [Algebra R A] [IsScalarTower R S A]
end Semiring
end IsScalarTower
namespace Subalgebra
open IsScalarTower
section Semiring
variable {S A B} [CommSemiring R] [CommSemiring S] [Semiring A] [Semiring B]
variable [Algebra R S] [Algebra S A] [Algebra R A] [Algebra S B] [Algebra R B]
variable [IsScalarTower R S A] [IsScalarTower R S B]
end Semiring
section CommSemiring
variable [CommSemiring R] [CommSemiring A] [Algebra R A] (S : Subalgebra R A)

theorem lhs_range_isScalarTower_toAlgHom :
    LinearMap.range (IsScalarTower.toAlgHom R S A : S →ₗ[R] A) = Subalgebra.toSubmodule S := by
  ext
  simp [algebraMap_eq]

end CommSemiring
end Subalgebra
