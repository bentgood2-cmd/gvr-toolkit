import Mathlib.Topology.Algebra.InfiniteSum.Basic

open Filter Finset Function Topology SummationFilter
variable {α β γ : Type*}
section HasProd
variable [CommMonoid α] [TopologicalSpace α]
variable {f g : β → α} {a b : α} {L : SummationFilter β}
variable [ContinuousMul α]
end HasProd
section tprod
variable [CommMonoid α] [TopologicalSpace α] {f g : β → α} {L : SummationFilter β}

theorem lhs_tprod_mulIndicator_of_disjoint_on_mulSupport_of_mem (s : γ → Set β) (f : β → α)
    (i : β) (hi : i ∈ ⋃ d, s d) (hs : Pairwise (Disjoint on (fun j ↦ s j ∩ f.mulSupport))) :
    ∏' d, (s d).mulIndicator f i = f i := by
  obtain ⟨j, hj⟩ := Set.mem_iUnion.mp hi
  rw [← tprod_subtype_eq_of_mulSupport_subset (s := {j})]
  · aesop
  · exact Set.mulSupport_subset_subsingleton_of_disjoint_on_mulSupport f hs i j hj

end tprod
