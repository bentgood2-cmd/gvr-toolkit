import Mathlib.MeasureTheory.Measure.MeasureSpaceDef

noncomputable section
open Set Function MeasurableSpace Filter ENNReal
open Filter hiding map
variable {α β δ : Type*} {ι : Sort*}
namespace MeasureTheory
section
variable [MeasurableSpace α] {μ μ₁ μ₂ : Measure α} {s s₁ s₂ t : Set α}
namespace Measure

theorem lhs_outerMeasure_le_iff {m : OuterMeasure α} : m ≤ μ.1 ↔ ∀ s, MeasurableSet s → m s ≤ μ s := by
  simpa only [μ.trimmed] using! OuterMeasure.le_trim_iff (m₂ := μ.1)

end Measure
end
end MeasureTheory
end
