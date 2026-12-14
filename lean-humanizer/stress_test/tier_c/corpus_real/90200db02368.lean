import Mathlib.MeasureTheory.Function.LpSeminorm.CompareExp

open Filter ENNReal
open scoped Topology
namespace MeasureTheory
section SameSpace
variable {α ε ε' : Type*} {m : MeasurableSpace α} {μ : Measure α} {f : α → ε}
  [TopologicalSpace ε] [ContinuousENorm ε]
  [TopologicalSpace ε'] [ESeminormedAddMonoid ε']
end SameSpace
section Bilinear
variable {α E F G ε ε' ε'' : Type*} {m : MeasurableSpace α}
  [NormedAddCommGroup E] [NormedAddCommGroup F] [NormedAddCommGroup G]
  [TopologicalSpace ε] [ENormedAddMonoid ε] [TopologicalSpace ε'] [ENormedAddMonoid ε']
  [TopologicalSpace ε''] [ENormedAddMonoid ε'']
  {μ : Measure α} {f : α → E} {g : α → F}
open NNReal
end Bilinear
section IsBoundedSMul
variable {𝕜 α E : Type*} {m : MeasurableSpace α} {μ : Measure α} [NormedRing 𝕜]
  [NormedAddCommGroup E] [MulActionWithZero 𝕜 E] [IsBoundedSMul 𝕜 E]
  {f : α → E} {φ : α → 𝕜}
end IsBoundedSMul
section Mul
variable {α : Type*} {_ : MeasurableSpace α} {𝕜 : Type*} [NormedRing 𝕜] {μ : Measure α}
  {p q r : ℝ≥0∞} {f : α → 𝕜} {φ : α → 𝕜}

theorem lhs_eLpNorm_le_eLpNorm_mul_eLpNorm_ennreal_of_pos {f g : α → ℝ≥0∞} (hr : 0 < r)
    [hpqr : HolderTriple p q r] :
    eLpNorm (f * g) r μ ≤ eLpNorm f p μ * eLpNorm g q μ := by
  simpa using! eLpNorm_le_eLpNorm_mul_eLpNorm_of_eNorm_of_pos (· * ·) 1 (fun hf hg ↦
    (hf.aemeasurable.fun_mul hg.aemeasurable).aestronglyMeasurable) (by simp) hr

end Mul
end MeasureTheory
