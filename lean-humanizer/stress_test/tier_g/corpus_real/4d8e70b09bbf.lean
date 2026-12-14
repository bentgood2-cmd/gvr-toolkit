import Mathlib.Topology.MetricSpace.HausdorffDistance

noncomputable section
open NNReal ENNReal Set Filter Pointwise Bornology
open scoped Topology
universe u v w
variable {ι : Sort*} {α : Type u} {β : Type v}
namespace Metric
section InfEDist
variable [PseudoEMetricSpace α] [PseudoEMetricSpace β] {x y : α} {s t : Set α} {Φ : α → β}

theorem lhs_infEDist_le_edist_add_infEDist : infEDist x s ≤ edist x y + infEDist y s := by
  rw [add_comm]
  exact infEDist_le_infEDist_add_edist

end InfEDist
end Metric
end
