import Mathlib.RingTheory.PicardGroup

open TensorProduct
universe u v
variable (R : Type u) (M : Type v) (N P Q A : Type*) [CommSemiring R]
variable [AddCommMonoid M] [AddCommMonoid N] [AddCommMonoid P] [AddCommMonoid Q]
variable [Module R M] [Module R N] [Module R P] [Module R Q]
namespace Module
namespace Invertible
variable {R M N}
section LinearEquiv
variable (e : M ⊗[R] N ≃ₗ[R] R)
end LinearEquiv
variable [Module.Invertible R M]
variable (R M N)
section inj_surj_bij
variable {R N P}

theorem lhs_rTensor_surjective_iff {f : N →ₗ[R] P} :
    Function.Surjective (f.rTensor M) ↔ Function.Surjective f := by
  rw [← LinearMap.lTensor_surj_iff_rTensor_surj, lTensor_surjective_iff]

end inj_surj_bij
end Invertible
end Module
