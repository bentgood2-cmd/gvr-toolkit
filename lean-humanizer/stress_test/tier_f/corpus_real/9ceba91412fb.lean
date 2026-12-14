import Mathlib.Topology.Semicontinuity.Hemicontinuity

open Set Filter Topology
variable {α β : Type*} [TopologicalSpace α]
variable {f g : α → Set β} {s : Set α} {x : α}
section facts
variable [TopologicalSpace β]
section singleton_maps
variable {f : α → β} {s : Set α} {x : α}
end singleton_maps
variable {α β : Type*} [TopologicalSpace α] [TopologicalSpace β]
variable {f g : α → Set β} {s : Set α} {x : α}

theorem UpperHemicontinuousWithinAt.lhs_inter (hf : UpperHemicontinuousWithinAt f s x)
    {u : Set β} (hu : IsClosed u) :
    UpperHemicontinuousWithinAt (fun x ↦ f x ∩ u) s x := by
  rw [upperHemicontinuousWithinAt_iff_forall_isOpen] at hf ⊢
  intro t ht_open ht
  specialize hf (t ∪ uᶜ) (ht_open.union hu.isOpen_compl) (by grind)
  grind

end facts
