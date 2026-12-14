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

theorem lhs_index_defined {K V : Set G} (hK : IsCompact K) (hV : (interior V).Nonempty) :
    ∃ n : ℕ, n ∈ Finset.card '' { t : Finset G | K ⊆ ⋃ g ∈ t, (fun h => g * h) ⁻¹' V } := by
  rcases compact_covered_by_mul_left_translates hK hV with ⟨t, ht⟩; exact ⟨#t, t, ht, rfl⟩

end haar
end Group
end Measure
end MeasureTheory
end
