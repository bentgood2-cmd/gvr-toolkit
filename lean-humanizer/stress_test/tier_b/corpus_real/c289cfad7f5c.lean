import Mathlib.MeasureTheory.Measure.Typeclasses.Probability

namespace MeasureTheory
open Set Measure Filter Function ENNReal
variable {α β : Type*} {m0 : MeasurableSpace α} [MeasurableSpace β] {μ : Measure α} {s : Set α}
section IsZeroOrProbabilityMeasure
end IsZeroOrProbabilityMeasure
section IsProbabilityMeasure
variable [IsProbabilityMeasure μ] {p : α → Prop} {f : β → α}

theorem lhs_prob_compl_eq_one_sub₀ (h : NullMeasurableSet s μ) : μ sᶜ = 1 - μ s := by
  rw [measure_compl₀ h (measure_ne_top _ _), measure_univ]

end IsProbabilityMeasure
end MeasureTheory
