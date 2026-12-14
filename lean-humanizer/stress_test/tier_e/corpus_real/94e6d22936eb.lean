import Mathlib.MeasureTheory.Integral.Lebesgue.Countable

namespace MeasureTheory
open Set ENNReal NNReal Measure
variable {α : Type*} [MeasurableSpace α] {μ : Measure α}
section FiniteMeasure
end FiniteMeasure
section DiracAndCount

theorem lhs_lintegral_count [MeasurableSingletonClass α] (f : α → ℝ≥0∞) :
    ∫⁻ a, f a ∂count = ∑' a, f a := by
  rw [count, lintegral_sum_measure]
  congr
  exact funext fun a => lintegral_dirac a f

end DiracAndCount
end MeasureTheory
