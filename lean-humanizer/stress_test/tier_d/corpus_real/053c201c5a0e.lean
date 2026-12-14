import Mathlib.MeasureTheory.Measure.Haar.Basic

noncomputable section
open Set Inv Function TopologicalSpace MeasurableSpace
open scoped NNReal ENNReal Pointwise Topology Finset
namespace MeasureTheory
namespace Measure
section Group
variable {G : Type*} [Group G]
namespace haar
variable [TopologicalSpace G]
variable [IsTopologicalGroup G]

theorem lhs_prehaar_le_index (K₀ : PositiveCompacts G) {U : Set G} (K : Compacts G)
    (hU : (interior U).Nonempty) : prehaar (K₀ : Set G) U K ≤ index (K : Set G) K₀ := by
  unfold prehaar; rw [div_le_iff₀] <;> norm_cast
  · apply le_index_mul K₀ K hU
  · exact index_pos K₀ hU

end haar
end Group
end Measure
end MeasureTheory
end
