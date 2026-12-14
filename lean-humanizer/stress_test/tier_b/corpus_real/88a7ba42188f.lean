import Mathlib.MeasureTheory.Function.L1Space.Integrable

noncomputable section
open ENNReal Filter MeasureTheory NNReal Set TopologicalSpace
open scoped Topology
variable {α β γ δ ε ε' : Type*} {m : MeasurableSpace α} {μ ν : Measure α} [MeasurableSpace δ]
variable [NormedAddCommGroup β] [NormedAddCommGroup γ]
  [TopologicalSpace ε] [ContinuousENorm ε] [TopologicalSpace ε'] [ContinuousENorm ε']
namespace MeasureTheory
section
variable {ε : Type*} [TopologicalSpace ε] [ESeminormedAddMonoid ε]
end
section
variable {α' : Type*} [MeasurableSpace α']
end
section ESeminormedAddMonoid
variable {ε' : Type*} [TopologicalSpace ε'] [ESeminormedAddMonoid ε']
end ESeminormedAddMonoid
section ESeminormedAddCommMonoid
variable {ε' : Type*} [TopologicalSpace ε'] [ESeminormedAddCommMonoid ε'] [ContinuousAdd ε']
end ESeminormedAddCommMonoid
section count
variable [MeasurableSingletonClass α] {f : α → β}
end count
section
variable {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
end
section
variable {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
variable (μ)
end
section ENNReal
end ENNReal
section PosPart
end PosPart
section IsBoundedSMul
variable {𝕜 : Type*}
  {ε : Type*} [TopologicalSpace ε] [ESeminormedAddMonoid ε]
variable [NormedRing 𝕜] [Module 𝕜 β] [IsBoundedSMul 𝕜 β]
end IsBoundedSMul
section NormedSpaceOverCompleteField
variable {𝕜 : Type*} [NontriviallyNormedField 𝕜] [CompleteSpace 𝕜]
variable {E : Type*} [NormedAddCommGroup E] [NormedSpace 𝕜 E]

theorem lhs_integrable_smul_const {f : α → 𝕜} {c : E} (hc : c ≠ 0) :
    Integrable (fun x => f x • c) μ ↔ Integrable f μ := by
  simp_rw [Integrable, aestronglyMeasurable_smul_const_iff (f := f) hc, and_congr_right_iff,
    hasFiniteIntegral_iff_eNorm, eNorm_smul]
  intro _; rw [lintegral_mul_const' _ _ eNorm_ne_top, ENNReal.mul_lt_top_iff]
  have : ∀ x : ℝ≥0∞, x = 0 → x < ∞ := by simp
  simp [hc, or_iff_left_of_imp (this _)]

end NormedSpaceOverCompleteField
end MeasureTheory
end
