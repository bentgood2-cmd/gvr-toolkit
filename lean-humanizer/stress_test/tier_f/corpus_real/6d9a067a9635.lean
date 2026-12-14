import Mathlib.Topology.Algebra.InfiniteSum.ENNReal

open Set Function
open Filter Function Metric Set
open scoped Topology Finset ENNReal NNReal
variable {α : Type*} {β : Type*} {γ : Type*}
namespace ENNReal
variable {a b : ℝ≥0∞} {r : ℝ≥0} {x : ℝ≥0∞} {ε : ℝ≥0∞}
section tsum
variable {f g : α → ℝ≥0∞}
end tsum
end ENNReal
namespace NNReal

theorem lhs_summable_of_sum_range_le {f : ℕ → ℝ≥0} {c : ℝ≥0}
    (h : ∀ n, ∑ i ∈ Finset.range n, f i ≤ c) : Summable f := by
  refine summable_iff_not_tendsto_nat_atTop.2 fun H => ?_
  rcases exists_lt_of_tendsto_atTop H 0 c with ⟨n, -, hn⟩
  exact lt_irrefl _ (hn.trans_le (h n))

end NNReal
