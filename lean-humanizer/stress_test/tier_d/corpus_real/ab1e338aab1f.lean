import Mathlib.Probability.Kernel.Disintegration.CondCDF

open MeasureTheory Set Filter TopologicalSpace
open scoped NNReal ENNReal MeasureTheory Topology
namespace MeasureTheory.Measure
variable {α : Type*} {mα : MeasurableSpace α} (ρ : Measure (α × ℝ))
end MeasureTheory.Measure
open MeasureTheory
namespace ProbabilityTheory
variable {α : Type*} {mα : MeasurableSpace α}
attribute [local instance] MeasureTheory.Measure.IsFiniteMeasure.IicSnd

theorem lhs_lintegral_preCDF_fst (ρ : Measure (α × ℝ)) (r : ℚ) [IsFiniteMeasure ρ] :
    ∫⁻ x, preCDF ρ r x ∂ρ.fst = ρ.IicSnd r univ := by
  rw [← setLIntegral_univ, setLIntegral_preCDF_fst ρ r MeasurableSet.univ]

end ProbabilityTheory
