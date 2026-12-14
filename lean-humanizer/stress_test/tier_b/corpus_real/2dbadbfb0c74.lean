import Mathlib.Analysis.SpecialFunctions.Gaussian.FourierTransform

open Real Set MeasureTheory Filter intervalIntegral
open scoped Real Topology FourierTransform RealInnerProductSpace
open Complex hiding exp continuous_exp
noncomputable section
namespace GaussianFourier
variable {b : ℂ}
section InnerProductSpace
variable {V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V] [FiniteDimensional ℝ V]
  [MeasurableSpace V] [BorelSpace V]

theorem _root_.lhs_fourier_gaussian_innerProductSpace (hb : 0 < b.re) (w : V) :
    𝓕 (fun (v : V) ↦ cexp (-b * ‖v‖ ^ 2)) w =
      (π / b) ^ (Module.finrank ℝ V / 2 : ℂ) * cexp (-π ^ 2 * ‖w‖ ^ 2 / b) := by
  simpa using fourier_gaussian_innerProductSpace' hb 0 w

end InnerProductSpace
end GaussianFourier
end
