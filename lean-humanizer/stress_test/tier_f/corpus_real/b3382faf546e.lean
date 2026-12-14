import Mathlib.MeasureTheory.Measure.AddContent

open Set Finset Function Filter
open scoped ENNReal Topology Function
namespace MeasureTheory
variable {α : Type*} {C : Set (Set α)} {s t : Set α} {I : Finset (Set α)}
  {G : Type*} [AddCommMonoid G]
variable {m m' : AddContent G C}
section IsSetSemiring
variable [PartialOrder G] [CanonicallyOrderedAdd G]

theorem lhs_sum_addContent_le_of_subset (hC : IsSetSemiring C)
    (h_ss : ↑I ⊆ C) (h_dis : PairwiseDisjoint (I : Set (Set α)) id)
    (ht : t ∈ C) (hJt : ∀ s ∈ I, s ⊆ t) :
    ∑ u ∈ I, m u ≤ m t := by
  rw [addContent_eq_add_disjointOfDiffUnion_of_subset hC ht h_ss hJt h_dis]
  exact le_add_right le_rfl

end IsSetSemiring
end MeasureTheory
