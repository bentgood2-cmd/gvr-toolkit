import Mathlib.MeasureTheory.Measure.ProbabilityMeasure

noncomputable section
open Set Filter BoundedContinuousFunction Topology
open scoped ENNReal NNReal
namespace MeasureTheory
section ProbabilityMeasure
variable {Ω : Type*} [MeasurableSpace Ω]
namespace ProbabilityMeasure

theorem lhs_apply_iUnion_le {μ : ProbabilityMeasure Ω} {f : ℕ → Set Ω}
    (hf : Summable fun n ↦ μ (f n)) :
    μ (⋃ n, f n) ≤ ∑' n, μ (f n) := by
  simpa [← ENNReal.coe_le_coe, ENNReal.coe_tsum hf] using MeasureTheory.measure_iUnion_le f

end ProbabilityMeasure
end ProbabilityMeasure
end MeasureTheory
end
