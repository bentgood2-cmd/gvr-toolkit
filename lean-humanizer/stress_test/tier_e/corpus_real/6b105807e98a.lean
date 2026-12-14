import Mathlib.LinearAlgebra.SesquilinearForm.Orthogonal

open Module LinearMap
variable {R R₁ R₂ M M₁ M₂ : Type*}
namespace Submodule
variable [CommSemiring R] [CommSemiring R₁] [CommSemiring R₂]
variable [AddCommMonoid M] [Module R M]
variable [AddCommMonoid M₁] [Module R₁ M₁]
variable [AddCommMonoid M₂] [Module R₂ M₂]
variable {I₁ : R₁ →+* R} {I₂ : R₂ →+* R}
variable {B : M₁ →ₛₗ[I₁] M₂ →ₛₗ[I₂] M}
variable {S T : Submodule R₁ M₁}

theorem lhs_ker_le_orthogonalBilin_flip (S) : ker B ≤ orthogonalBilin B.flip S := by
  rw [← flip_flip B]; exact ker_flip_le_orthogonalBilin S

end Submodule
