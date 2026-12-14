import Mathlib.Analysis.Distribution.ContDiffMapSupportedIn

open TopologicalSpace Set Function UniformSpace WithSeminorms
open scoped BoundedContinuousFunction Topology NNReal ContDiff
variable (𝕜 E F F' : Type*) [NontriviallyNormedField 𝕜]
  [NormedAddCommGroup E] [NormedSpace ℝ E]
  [NormedAddCommGroup F] [NormedSpace ℝ F] [NormedSpace 𝕜 F] [SMulCommClass ℝ 𝕜 F]
  [NormedAddCommGroup F'] [NormedSpace ℝ F'] [NormedSpace 𝕜 F'] [SMulCommClass ℝ 𝕜 F']
  {n n₁ n₂ k : ℕ∞} {K K₁ K₂ : Compacts E}
open scoped Distributions
open ContDiffMapSupportedInClass
namespace ContDiffMapSupportedInClass
end ContDiffMapSupportedInClass
namespace ContDiffMapSupportedIn
variable {E F F'}
section AddCommGroup
end AddCommGroup
section Module
end Module
section Topology
variable (E F n K)
variable {E F n K}

theorem lhs_norm_toBoundedContinuousFunction (f : 𝓓^{n}_{K}(E, F)) :
    ‖(f : E →ᵇ F)‖ = N[𝕜]_{K, n, 0} f := by
  simp [BoundedContinuousFunction.norm_eq_iSup_norm,
    ContDiffMapSupportedIn.seminorm_apply, structureMapCLM_apply]

end Topology
end ContDiffMapSupportedIn
