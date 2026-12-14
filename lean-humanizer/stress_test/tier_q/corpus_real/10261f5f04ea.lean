import Mathlib.LinearAlgebra.TensorProduct.Map

set_option doc.verso true
set_option doc.verso.suggestions false
section Semiring
variable {R R₂ R₃ : Type*}
variable [CommSemiring R] [CommSemiring R₂] [CommSemiring R₃]
variable {σ₁₂ : R →+* R₂} {σ₂₃ : R₂ →+* R₃} {σ₁₃ : R →+* R₃}
variable {M N P Q S : Type*}
variable {M₂ M₃ N₂ N₃ P₃ : Type*}
variable [AddCommMonoid M] [AddCommMonoid N] [AddCommMonoid P] [AddCommMonoid Q] [AddCommMonoid S]
variable [AddCommMonoid M₂] [AddCommMonoid N₂]
variable [AddCommMonoid M₃] [AddCommMonoid N₃] [AddCommMonoid P₃]
variable [Module R M] [Module R N] [Module R S]
variable [Module R₂ M₂] [Module R₂ N₂]
variable [Module R₃ M₃] [Module R₃ N₃] [Module R₃ P₃]
variable (M N)
namespace TensorProduct
variable [Module R P] [Module R Q]
variable {M N}
open LinearMap
section
variable [RingHomCompTriple σ₁₂ σ₂₃ σ₁₃]
attribute [local ext high] ext

theorem lhs_map_id : map (id : M →ₗ[R] M) (id : N →ₗ[R] N) = .id := by
  ext
  simp only [mk_apply, id_coe, compr₂ₛₗ_apply, _root_.id, map_tmul]

end
end TensorProduct
end Semiring
