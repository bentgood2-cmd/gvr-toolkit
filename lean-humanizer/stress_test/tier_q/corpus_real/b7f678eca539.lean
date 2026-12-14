import Mathlib.Topology.Compactness.Lindelof

open Set Filter Topology TopologicalSpace
universe u v
variable {X : Type u} {Y : Type v} {ι : Type*}
variable [TopologicalSpace X] [TopologicalSpace Y] {s t : Set X}
section Lindelof

theorem HereditarilyLindelofSpace.lhs_of_forall_isOpen (H : ∀ s : Set X, IsOpen s → IsLindelof s) :
    HereditarilyLindelofSpace X := by
  refine ⟨fun s _ ↦ isLindelof_of_countable_subcover fun U U_open hU ↦ ?_⟩
  obtain ⟨t, t_count, ht⟩ := H (⋃ i, U i) (isOpen_iUnion U_open)
    |>.elim_countable_subcover U U_open subset_rfl
  exact ⟨t, t_count, hU.trans ht⟩

end Lindelof
