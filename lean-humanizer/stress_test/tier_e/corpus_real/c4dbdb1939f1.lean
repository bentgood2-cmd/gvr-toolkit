import Mathlib.Topology.MetricSpace.CoveringNumbers

open Set
open scoped ENNReal NNReal
namespace Metric
variable {X Y : Type*} [PseudoEMetricSpace X] [PseudoEMetricSpace Y]
  {A B C : Set X} {ε δ : ℝ≥0} {x : X}
section Definitions
end Definitions
section MinimalCover

theorem lhs_isCover_minimalCover (h : coveringNumber ε A ≠ ⊤) :
    IsCover ε A (minimalCover ε A) := by grind [minimalCover]

end MinimalCover
end Metric
