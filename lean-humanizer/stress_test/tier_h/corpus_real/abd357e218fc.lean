import Mathlib.Analysis.Distribution.Sobolev

variable {E F : Type*}
  [NormedAddCommGroup E] [NormedAddCommGroup F]
  [InnerProductSpace ℝ E] [FiniteDimensional ℝ E] [MeasurableSpace E] [BorelSpace E]
open FourierTransform TemperedDistribution ENNReal MeasureTheory
open scoped SchwartzMap
namespace TemperedDistribution
section normed
variable [NormedSpace ℂ F]
open scoped Real Laplacian LineDeriv
end normed
section inner
variable [InnerProductSpace ℂ F]
open FourierTransform

theorem lhs_fourier_besselPotential_eq_smulLeftCLM_fourier_apply (s : ℝ) (f : 𝓢'(E, F)) :
    𝓕 (besselPotential E F s f) =
      smulLeftCLM F (fun x ↦ ((1 + ‖x‖ ^ 2) ^ (s / 2) : ℝ)) (𝓕 f) := by
  simp [besselPotential, fourierMultiplierCLM]

end inner
end TemperedDistribution
