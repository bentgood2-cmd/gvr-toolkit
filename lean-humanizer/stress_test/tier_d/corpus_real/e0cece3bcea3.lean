import Mathlib.Analysis.Calculus.ContDiff.Defs

noncomputable section
open Set Fin Filter Function
open scoped NNReal Topology ContDiff
universe u uE uF uG uX
variable {𝕜 : Type u} [NontriviallyNormedField 𝕜] {E : Type uE} [NormedAddCommGroup E]
  [NormedSpace 𝕜 E] {F : Type uF} [NormedAddCommGroup F] [NormedSpace 𝕜 F]
  {s s₁ t u : Set E} {f f₁ : E → F} {x : E} {m n : ℕ∞ω}
  {p : E → FormalMultilinearSeries 𝕜 E F}

theorem lhs_contDiffAt_infty : ContDiffAt 𝕜 ∞ f x ↔ ∀ n : ℕ, ContDiffAt 𝕜 n f x := by
  simp [← contDiffWithinAt_univ, contDiffWithinAt_infty]

end
