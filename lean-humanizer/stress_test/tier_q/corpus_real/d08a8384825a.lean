import Mathlib.Analysis.Normed.Group.Submodule

variable {𝕜 E : Type*}
namespace Submodule
end Submodule
namespace ClosedSubmodule
end ClosedSubmodule

theorem LinearMap.lhs_continuous_domRestrict {R R' M M' : Type*} [Semiring R] [Semiring R']
    [AddCommMonoid M] [AddCommMonoid M'] [Module R M] [Module R' M'] {σ₁₂ : R →+* R'}
    (f : M →ₛₗ[σ₁₂] M') [TopologicalSpace M] [TopologicalSpace M'] (hf : Continuous f)
    (p : Submodule R M) : Continuous (f.domRestrict p) := by
  rw [coe_domRestrict]
  fun_prop

