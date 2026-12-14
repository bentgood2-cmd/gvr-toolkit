import Mathlib.Geometry.Manifold.IsManifold.Basic

open Topology
noncomputable section
universe u v w u' v' w'
namespace PartialEquiv
end PartialEquiv
open Set Filter Function PartialEquiv
open scoped Manifold Topology ContDiff
section
variable {𝕜 : Type*} [NontriviallyNormedField 𝕜] {E : Type*} [NormedAddCommGroup E]
  [NormedSpace 𝕜 E] {H : Type*} [TopologicalSpace H] (I : ModelWithCorners 𝕜 E H)
namespace ModelWithCorners

theorem lhs_range_subset_closure_interior : range I ⊆ closure (interior (range I)) := by
  by_cases h : IsRCLikeNormedField 𝕜
  · let := h.rclike 𝕜
    let := NormedSpace.restrictScalars ℝ 𝕜 E
    rw [Convex.closure_interior_eq_closure_of_nonempty_interior (𝕜 := ℝ)]
    · apply subset_closure
    · apply I.convex_range
    · apply I.nonempty_interior
  · simp [range_eq_univ_of_not_isRCLikeNormedField I h]

end ModelWithCorners
end
end
