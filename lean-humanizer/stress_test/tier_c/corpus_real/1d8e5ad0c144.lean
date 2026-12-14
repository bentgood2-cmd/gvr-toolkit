import Mathlib.Analysis.Calculus.ContDiff.FTaylorSeries

noncomputable section
open ENat Topology Filter Set Fin Filter Function
open scoped ContDiff Pointwise
universe u uE uF
variable {𝕜 : Type u} [NontriviallyNormedField 𝕜] {E : Type uE} [NormedAddCommGroup E]
  [NormedSpace 𝕜 E] {F : Type uF} [NormedAddCommGroup F] [NormedSpace 𝕜 F]
  {s t u : Set E} {f f₁ : E → F} {x : E} {m n N : ℕ∞ω}
  {p : E → FormalMultilinearSeries 𝕜 E F}
variable (𝕜)
variable {𝕜}
variable (𝕜)
variable {𝕜}

theorem lhs_norm_iteratedFDeriv_one (f : E → F) :
    ‖iteratedFDeriv 𝕜 1 f x‖ = ‖fderiv 𝕜 f x‖ := by
  rw [← iteratedFDerivWithin_univ, ← fderivWithin_univ]
  exact norm_iteratedFDerivWithin_one f uniqueDiffWithinAt_univ

end
