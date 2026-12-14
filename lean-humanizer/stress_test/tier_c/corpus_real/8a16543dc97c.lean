import Mathlib.MeasureTheory.Integral.IntervalIntegral.Basic

noncomputable section
open MeasureTheory Set Filter Function TopologicalSpace
open scoped Topology Filter ENNReal Interval NNReal
variable {ι 𝕜 ε ε' E F A : Type*} [NormedAddCommGroup E]
  [TopologicalSpace ε] [ENormedAddMonoid ε] [TopologicalSpace ε'] [ENormedAddMonoid ε']
section
variable [PseudoMetrizableSpace ε] {f : ℝ → ε} {a b : ℝ} {μ : Measure ℝ}
end
namespace IntervalIntegrable
section
variable {f : ℝ → ε} {a b c d : ℝ} {μ ν : Measure ℝ}
variable [PseudoMetrizableSpace ε]
end
variable [NormedRing A] {f g : ℝ → ε} {a b : ℝ} {μ : Measure ℝ}
section Mul
end Mul
section SMul
variable {f : ℝ → 𝕜} {g : ℝ → E} [NormedRing 𝕜] [Module 𝕜 E] [IsBoundedSMul 𝕜 E]
end SMul
variable [PseudoMetrizableSpace ε]
end IntervalIntegrable
section
variable {μ : Measure ℝ} [IsLocallyFiniteMeasure μ]
end
section
variable {μ : Measure ℝ} [IsLocallyFiniteMeasure μ] [ConditionallyCompleteLinearOrder E]
  [OrderTopology E] [SecondCountableTopology E]
end
section
variable {f : ℝ → E}
end
variable [NormedSpace ℝ E]
namespace intervalIntegral
section Basic
variable {a b : ℝ} {f g : ℝ → E} {μ : Measure ℝ}
end Basic
section ContinuousLinearMap
variable {a b : ℝ} {μ : Measure ℝ} {f : ℝ → E}
variable [RCLike 𝕜] [NormedSpace 𝕜 E] [NormedAddCommGroup F] [NormedSpace 𝕜 F]
open ContinuousLinearMap
variable [NormedSpace ℝ F] [CompleteSpace F]
end ContinuousLinearMap
section LinearIsometry
variable {a b : ℝ} {μ : Measure ℝ} {f : ℝ → E} [RCLike 𝕜]
variable [NormedAddCommGroup F] [NormedSpace 𝕜 E] [NormedSpace 𝕜 F]
variable [NormedSpace ℝ F] [CompleteSpace E] [CompleteSpace F]
end LinearIsometry
section RCLike
variable {𝕜 : Type*} [RCLike 𝕜] {f : ℝ → 𝕜} {a b : ℝ} {μ : Measure ℝ}
end RCLike
section Comp
variable {a b c d : ℝ} (f : ℝ → E)
end Comp
section OrderClosedTopology
variable {a b c d : ℝ} {f g : ℝ → E} {μ : Measure ℝ}

theorem lhs_integral_Iio_sub_Iio (hf : IntegrableOn f (Iio b) μ) (hab : a ≤ b) :
    ∫ x in Iio b, f x ∂μ - ∫ x in Iio a, f x ∂μ = ∫ x in Ico a b, f x ∂μ := by
  have ha : IntegrableOn f (Iio a) μ := hf.mono_set (Iio_subset_Iio hab)
  have h : IntegrableOn f (Ico a b) μ := hf.mono_set Ico_subset_Iio_self
  rw [sub_eq_iff_eq_add', ← setIntegral_union (by grind) measurableSet_Ico ha h,
      Iio_union_Ico_eq_Iio hab]

end OrderClosedTopology
end intervalIntegral
end
