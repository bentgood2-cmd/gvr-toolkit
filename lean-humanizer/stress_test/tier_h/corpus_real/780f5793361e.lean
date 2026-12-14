import Mathlib.MeasureTheory.Measure.Module

set_option doc.verso true
set_option doc.verso.suggestions false
open Set Function
open scoped NNReal ENNReal
namespace MeasureTheory.Measure
variable {α ι R R' : Type*} {mα : MeasurableSpace α}
  {μ ν : Measure α} {s t : Set α} {c : ℝ≥0∞}
section SMul
variable [SMul R ℝ≥0∞] [IsScalarTower R ℝ≥0∞ ℝ≥0∞] [SMul R' ℝ≥0∞] [IsScalarTower R' ℝ≥0∞ ℝ≥0∞]
end SMul

theorem lhs_ae_ennreal_smul_measure_iff {p : α → Prop} (hc : c ≠ 0) :
    (∀ᵐ x ∂c • μ, p x) ↔ ∀ᵐ x ∂μ, p x := by simp [ae_iff, hc]

end MeasureTheory.Measure
