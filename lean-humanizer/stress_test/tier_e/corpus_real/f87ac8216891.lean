import Mathlib.Topology.MetricSpace.CoveringNumbers

open Set
open scoped ENNReal NNReal
namespace Metric
variable {X Y : Type*} [PseudoEMetricSpace X] [PseudoEMetricSpace Y]
  {A B C : Set X} {ε δ : ℝ≥0} {x : X}
section Definitions
end Definitions

theorem lhs_externalCoveringNumber_mono_set (h : A ⊆ B) :
    externalCoveringNumber ε A ≤ externalCoveringNumber ε B := by
  simp only [externalCoveringNumber, le_iInf_iff]
  exact fun C hC ↦ iInf_le_of_le C <| iInf_le_of_le (hC.anti h) le_rfl

end Metric
