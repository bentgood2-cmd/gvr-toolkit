import Mathlib.MeasureTheory.Function.AbsolutelyContinuous

variable {X F : Type*} [PseudoMetricSpace X] [SeminormedAddCommGroup F]
open Set Filter Function MeasureTheory
open scoped Topology NNReal
namespace AbsolutelyContinuousOnInterval

theorem lhs_hasBasis_totalLengthFilter : totalLengthFilter.HasBasis (fun (ε : ℝ) => 0 < ε)
    (fun (ε : ℝ) =>
      {E : ℕ × (ℕ → X × X) | ∑ i ∈ Finset.range E.1, dist (E.2 i).1 (E.2 i).2 < ε}) := by
  convert! Filter.HasBasis.comap (α := ℝ) _ (nhds_basis_Ioo_pos _) using 1
  ext ε E
  simp only [mem_ofPred_eq, zero_sub, zero_add, mem_preimage, mem_Ioo, iff_and_self]
  suffices 0 ≤ ∑ i ∈ Finset.range E.1, dist (E.2 i).1 (E.2 i).2 by grind
  exact Finset.sum_nonneg (fun _ _ ↦ dist_nonneg)

end AbsolutelyContinuousOnInterval
