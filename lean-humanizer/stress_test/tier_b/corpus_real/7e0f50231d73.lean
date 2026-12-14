import Mathlib.Probability.Kernel.Disintegration.MeasurableStieltjes

open MeasureTheory Set Filter TopologicalSpace
open scoped NNReal ENNReal MeasureTheory Topology
namespace ProbabilityTheory
variable {α : Type*}
section IsMeasurableRatCDF
variable {f : α → ℚ → ℝ}
variable [MeasurableSpace α]
end IsMeasurableRatCDF
section DefaultRatCDF

theorem lhs_tendsto_defaultRatCDF_atBot : Tendsto defaultRatCDF atBot (𝓝 0) := by
  refine (tendsto_congr' ?_).mp tendsto_const_nhds
  rw [EventuallyEq, eventually_atBot]
  refine ⟨-1, fun q hq => (ite_eq_left (hq.trans_lt ?_)).symm⟩
  linarith

end DefaultRatCDF
end ProbabilityTheory
