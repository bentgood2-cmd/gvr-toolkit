import Mathlib.Analysis.LocallyConvex.Polar

variable {𝕜 E F : Type*}
namespace LinearMap
section NormedRing
variable [NormedCommRing 𝕜] [AddCommMonoid E] [AddCommMonoid F]
variable [Module 𝕜 E] [Module 𝕜 F]
variable (B : E →ₗ[𝕜] F →ₗ[𝕜] 𝕜)

theorem lhs_polar_zero : B.polar ({0} : Set E) = Set.univ := by
  simp only [polar_singleton, map_zero, LinearMap.zero_apply, norm_zero, zero_le_one,
    Set.ofPred_true]

end NormedRing
end LinearMap
