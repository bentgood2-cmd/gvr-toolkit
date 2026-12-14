import Mathlib.MeasureTheory.Measure.PreVariation

variable {X : Type*} [MeasurableSpace X]
open NNReal ENNReal Function CompleteLattice
namespace MeasureTheory
section
variable (f : Set X → ℝ≥0∞)
end
namespace preVariation
variable (f : Set X → ℝ≥0∞)
end preVariation
namespace preVariation
variable {f : Set X → ℝ≥0∞}
end preVariation
variable (f : Set X → ℝ≥0∞)

theorem lhs_preVariation_zero :
    preVariation (0 : Set X → ℝ≥0∞) isSigmaSubadditiveSetFun_zero (by simp) = 0 := by
  ext; simp [preVariation_apply]

end MeasureTheory
