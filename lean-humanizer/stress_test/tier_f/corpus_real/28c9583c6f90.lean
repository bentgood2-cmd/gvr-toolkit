import Mathlib.Order.ConditionallyCompleteLattice.Finset

open Set
variable {ι α β : Type*}
section ConditionallyCompleteLattice
variable [ConditionallyCompleteLattice α]
end ConditionallyCompleteLattice
section ConditionallyCompleteLinearOrder
variable [ConditionallyCompleteLinearOrder α] {s : Set α} {a b : α}
section ConditionallyCompletePartialOrderSup
variable [ConditionallyCompletePartialOrderSup β] {f : α → β}
end ConditionallyCompletePartialOrderSup
section ConditionallyCompletePartialOrder
variable [ConditionallyCompletePartialOrder β] {f : α → β}
end ConditionallyCompletePartialOrder
variable (f : ι → α)

theorem Finset.lhs_ciSup_mem_image {s : Finset ι} (h : ∃ x ∈ s, sSup ∅ ≤ f x) :
    ⨆ i ∈ s, f i ∈ s.image f := by
  rw [ciSup_eq_max'_image _ h]
  exact max'_mem (image f s) _

end ConditionallyCompleteLinearOrder
