import Mathlib.Analysis.Fourier.LpSpace

noncomputable section
section FourierTransform
variable {E F : Type*}
  [NormedAddCommGroup E] [MeasurableSpace E] [BorelSpace E]
  [NormedAddCommGroup F] [InnerProductSpace ℂ F] [CompleteSpace F]
open SchwartzMap MeasureTheory FourierTransform
open scoped ComplexInnerProductSpace
variable [InnerProductSpace ℝ E] [FiniteDimensional ℝ E]
namespace MeasureTheory.Lp
end MeasureTheory.Lp

theorem SchwartzMap.lhs_toLp_fourierInv_eq (f : 𝓢(E, F)) : 𝓕⁻ (f.toLp 2) = (𝓕⁻ f).toLp 2 := by
  apply LinearMap.extendOfNorm_eq
  · exact SchwartzMap.denseRange_toLpCLM ENNReal.ofNat_ne_top
  use 1
  intro f
  rw [one_mul]
  convert! (norm_fourier_toL2_eq (𝓕⁻ f)).symm.le
  simp

end FourierTransform
end
