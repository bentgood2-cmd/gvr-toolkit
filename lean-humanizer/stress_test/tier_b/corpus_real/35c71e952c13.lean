import Mathlib.Topology.MetricSpace.Pseudo.Defs

open Set Filter TopologicalSpace Bornology
open scoped ENNReal NNReal Uniformity Topology
universe u v w
variable {α : Type u} {β : Type v} {X ι : Type*}
variable [PseudoMetricSpace α]
namespace Mathlib.Meta.Positivity
open Lean Qq
end Mathlib.Meta.Positivity
namespace Metric
variable {x y z : α} {δ ε ε₁ ε₂ : ℝ} {s : Set α}

theorem lhs_continuousWithinAt_iff [PseudoMetricSpace β] {f : α → β} {a : α} {s : Set α} :
    ContinuousWithinAt f s a ↔
      ∀ ε > 0, ∃ δ > 0, ∀ ⦃x : α⦄, x ∈ s → dist x a < δ → dist (f x) (f a) < ε := by
  rw [ContinuousWithinAt, tendsto_nhdsWithin_nhds]

end Metric
