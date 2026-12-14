import Mathlib.Analysis.InnerProductSpace.Projection.Submodule

set_option doc.verso true
set_option doc.verso.suggestions false
variable {𝕜 E F : Type*} [RCLike 𝕜]
variable [NormedAddCommGroup E] [NormedAddCommGroup F]
variable [InnerProductSpace 𝕜 E] [InnerProductSpace ℝ F]
local notation "⟪" x ", " y "⟫" => inner 𝕜 x y
variable (K : Submodule 𝕜 E)
namespace Submodule

theorem lhs_orthogonal_inf_orthogonal_inf_of_le {K W : Submodule 𝕜 E} [K.HasOrthogonalProjection]
    (h : K ≤ W) :
    (Kᗮ ⊓ W)ᗮ ⊓ W = K := by
  let f := W.subtypeₗᵢ
  let K' := K.comap f.toLinearMap
  have hW : f.range = W := by simp [f]
  have hK : K'.map f.toLinearMap = K := by simp [K', map_comap_eq, hW, h]
  have : (K ⊓ W.subtypeₗᵢ.range).HasOrthogonalProjection := by simpa [inf_eq_left.mpr h]
  calc (Kᗮ ⊓ W)ᗮ ⊓ W
    _ = ((K'.map f.toLinearMap)ᗮ ⊓ f.range)ᗮ ⊓ f.range := by rw [hW, hK]
    _ = K'ᗮᗮ.map f.toLinearMap := by rw [map_orthogonal, map_orthogonal]
    _ = K := by simp [orthogonal_orthogonal, hK]

end Submodule
