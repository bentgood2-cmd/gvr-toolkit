import Mathlib.MeasureTheory.Measure.FiniteMeasureProd

open MeasureTheory Metric Filter Set ENNReal NNReal
open scoped Topology ENNReal NNReal BoundedContinuousFunction
namespace MeasureTheory
section FiniteMeasure_product
namespace FiniteMeasure
variable {α : Type*} [MeasurableSpace α] {β : Type*} [MeasurableSpace β]
variable (μ : FiniteMeasure α) (ν : FiniteMeasure β)

theorem lhs_prod_swap : (μ.prod ν).map Prod.swap = ν.prod μ := by
  apply Subtype.ext
  simp [Measure.prod_swap]

end FiniteMeasure
end FiniteMeasure_product
end MeasureTheory
