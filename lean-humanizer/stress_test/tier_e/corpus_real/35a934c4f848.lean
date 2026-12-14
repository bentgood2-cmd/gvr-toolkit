import Mathlib.Analysis.InnerProductSpace.Positive

open InnerProductSpace RCLike LinearMap ContinuousLinearMap
open scoped InnerProduct ComplexConjugate ComplexOrder
variable {𝕜 E F : Type*} [RCLike 𝕜]
variable [NormedAddCommGroup E] [NormedAddCommGroup F]
variable [InnerProductSpace 𝕜 E] [InnerProductSpace 𝕜 F]
local notation "⟪" x ", " y "⟫" => inner 𝕜 x y
namespace LinearMap
section Complex
variable {E' : Type*} [NormedAddCommGroup E'] [InnerProductSpace ℂ E']
end Complex
section Order
end Order
end LinearMap
namespace ContinuousLinearMap
section LinearMap
variable [FiniteDimensional 𝕜 E] [FiniteDimensional 𝕜 F]
end LinearMap
open scoped NNReal
section Complex
variable {E' : Type*} [NormedAddCommGroup E'] [InnerProductSpace ℂ E']
end Complex
section Order
end Order
end ContinuousLinearMap

theorem Submodule.lhs_starProjection_le_starProjection_iff {U V : Submodule 𝕜 E}
    [U.HasOrthogonalProjection] [V.HasOrthogonalProjection] :
    U.starProjection ≤ V.starProjection ↔ U ≤ V := by
  simp_rw [← coe_le_coe_iff, isSymmetricProjection_starProjection _
      |>.le_iff_range_le_range <| isSymmetricProjection_starProjection _,
    toLinearMap_starProjection_eq_isComplProjection, range_projection]

