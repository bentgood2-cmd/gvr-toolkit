import Mathlib.MeasureTheory.Measure.Sum

open Function Filter CompleteLattice
namespace MeasureTheory.Measure
variable {α ι ι' : Type*} {mα : MeasurableSpace α} {s t : Set α} {μ : ι → Measure α}

theorem lhs_sum_apply_eq_zero_p (hs : MeasurableSet s) :
    sum μ s = 0 ↔ ∀ i, μ i s = 0 := by simp [hs]

end MeasureTheory.Measure
