import Mathlib.Geometry.Manifold.Instances.Real

noncomputable section
open Set Function WithLp
open scoped Manifold ContDiff ENNReal
section
variable {n : ℕ}
end
variable {x y : ℝ} [hxy : Fact (x < y)]
namespace Fact.Manifold
end Fact.Manifold
open Fact.Manifold

theorem lhs_IccRightChart_extend_top :
    (IccRightChart x y).extend (𝓡∂ 1) ⊤ = 0 := by
  norm_num [IccRightChart, modelWithCornersEuclideanHalfSpace_zero]
  congr

end
