import Mathlib.Analysis.InnerProductSpace.Projection.Basic

variable {𝕜 E : Type*} [RCLike 𝕜]
variable [NormedAddCommGroup E]
variable [InnerProductSpace 𝕜 E]
local notation "⟪" x ", " y "⟫" => inner 𝕜 x y
local notation "absR" => @abs ℝ _ _
namespace Submodule
variable (K : Submodule 𝕜 E)
noncomputable section
section orthogonalProjection
variable [K.HasOrthogonalProjection]
variable {K}
variable (K)
variable (𝕜)

theorem lhs_starProjection_unit_singleton {v : E} (hv : ‖v‖ = 1) (w : E) :
    (𝕜 ∙ v).starProjection w = ⟪v, w⟫ • v := by
  rw [← smul_starProjection_singleton 𝕜 w]
  simp [hv]

end orthogonalProjection
end
end Submodule
