import Mathlib.Analysis.Normed.Operator.LinearIsometry

open Function Set Topology
variable {R R₂ R₃ E E₂ E₃ F 𝓕 : Type*} [Semiring R] [Semiring R₂] [Semiring R₃]
  {σ₁₂ : R →+* R₂} {σ₂₁ : R₂ →+* R} {σ₁₃ : R →+* R₃} {σ₃₁ : R₃ →+* R}
  {σ₂₃ : R₂ →+* R₃} {σ₃₂ : R₃ →+* R₂} [RingHomInvPair σ₁₂ σ₂₁] [RingHomInvPair σ₂₁ σ₁₂]
  [RingHomInvPair σ₁₃ σ₃₁] [RingHomInvPair σ₃₁ σ₁₃] [RingHomInvPair σ₂₃ σ₃₂]
  [RingHomInvPair σ₃₂ σ₂₃] [RingHomCompTriple σ₁₂ σ₂₃ σ₁₃] [RingHomCompTriple σ₃₂ σ₂₁ σ₃₁]
  [SeminormedAddCommGroup E] [SeminormedAddCommGroup E₂] [SeminormedAddCommGroup E₃]
  [Module R E] [Module R₂ E₂] [Module R₃ E₃]
  [NormedAddCommGroup F] [Module R F]
namespace SemilinearIsometryClass
variable [FunLike 𝓕 E E₂]
end SemilinearIsometryClass
namespace LinearIsometry
variable (f : E →ₛₗᵢ[σ₁₂] E₂) (f₁ : F →ₛₗᵢ[σ₁₂] E₂)
variable [FunLike 𝓕 E E₂]
section assoc
variable {R₄ E₄ : Type*} [Semiring R₄] [SeminormedAddCommGroup E₄] [Module R₄ E₄]
  {σ₁₄ : R →+* R₄} {σ₂₄ : R₂ →+* R₄} {σ₃₄ : R₃ →+* R₄}
  [RingHomCompTriple σ₁₂ σ₂₄ σ₁₄] [RingHomCompTriple σ₂₃ σ₃₄ σ₂₄] [RingHomCompTriple σ₁₃ σ₃₄ σ₁₄]
end assoc
section submoduleMap
variable {R M M₁ : Type*}
variable [Ring R] [SeminormedAddCommGroup M] [SeminormedAddCommGroup M₁]
variable [Module R M] [Module R M₁]
end submoduleMap
end LinearIsometry
namespace Submodule
variable {R' : Type*} [Ring R'] [Module R' E] (p : Submodule R' E)
end Submodule
namespace SemilinearIsometryEquivClass
variable (𝓕)
end SemilinearIsometryEquivClass
namespace LinearIsometryEquiv
variable (e : E ≃ₛₗᵢ[σ₁₂] E₂)

theorem lhs_nnNorm_map (x : E) : ‖e x‖₊ = ‖x‖₊ := by simp

end LinearIsometryEquiv
