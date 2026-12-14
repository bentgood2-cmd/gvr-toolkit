import Mathlib.Analysis.Convex.StrictConvexSpace

open Convex Set Metric
variable (𝕜 : Type*) {E : Type*} [NormedField 𝕜] [PartialOrder 𝕜]
  [NormedAddCommGroup E] [NormedSpace 𝕜 E]
variable [NormedSpace ℝ E]
variable [StrictConvexSpace ℝ E] {x y z : E} {a b r : ℝ}

theorem lhs_abs_lt_norm_sub_of_not_sameRay (h : ¬SameRay ℝ x y) : |‖x‖ - ‖y‖| < ‖x - y‖ := by
  refine abs_sub_lt_iff.2 ⟨lt_norm_sub_of_not_sameRay h, ?_⟩
  rw [norm_sub_rev]
  exact lt_norm_sub_of_not_sameRay (mt SameRay.symm h)

