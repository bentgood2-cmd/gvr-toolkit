import Mathlib.MeasureTheory.Integral.Bochner.SumMeasure

open Filter Set
open scoped ENNReal NNReal Topology
namespace MeasureTheory
variable {ι X E : Type*} [Countable ι] {mX : MeasurableSpace X} [NormedAddCommGroup E]
  {μ : ι → Measure X} {f : X → E}
section Integrable
section Dirac
variable [MeasurableSingletonClass X] {x : ι → X} {c : ι → ℝ≥0∞}
end Dirac
end Integrable
section Integral
variable [NormedSpace ℝ E]
section Dirac
variable [MeasurableSingletonClass X] {x : ι → X} {c : ι → ℝ≥0∞}

theorem lhs_hasSum_integral_sum_dirac [CompleteSpace E] (hc : ∀ i, c i ≠ ∞)
    (hf : Summable (fun i ↦ (c i).toReal * ‖f (x i)‖)) :
    HasSum (fun i ↦ (c i).toReal • f (x i))
      (∫ x, f x ∂Measure.sum (fun i ↦ (c i) • .dirac (x i))) := by
  simpa using hasSum_integral_measure (integrable_sum_dirac hc hf)

end Dirac
end Integral
end MeasureTheory
