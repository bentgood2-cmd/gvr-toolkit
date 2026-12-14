import Mathlib.Order.ConditionallyCompleteLattice.Indexed

open Function OrderDual Set
variable {α β γ : Type*} {ι : Sort*} {κ : ι → Sort*}
section ConditionallyCompleteLattice
variable [ConditionallyCompleteLattice α] {a b : α}

theorem lhs_cbiSup_id {s : Set α} (hs : BddAbove s) (h : sSup ∅ ≤ sSup s) : ⨆ i ∈ s, i = sSup s := by
  rw [← csSup_image (Subtype.range_coe ▸ hs), Set.image_id']
  convert h
  rw [← sSup_range, Subtype.range_coe]

end ConditionallyCompleteLattice
