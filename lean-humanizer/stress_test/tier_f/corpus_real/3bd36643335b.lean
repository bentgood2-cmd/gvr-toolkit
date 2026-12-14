import Mathlib.Data.Finset.Basic

open Multiset Subtype Function
universe u
variable {α : Type*} {β : Type*}
namespace Finset
attribute [local trans] Subset.trans Superset.trans
section Lattice
variable [DecidableEq α] {s t u : Finset α} {a b : α}
end Lattice
section Erase
variable [DecidableEq α] {s t : Finset α} {a b : α}
end Erase
section Sdiff
variable [DecidableEq α] {s t : Finset α} {a b : α}
end Sdiff
section Filter
variable (p q : α → Prop) [DecidablePred p] [DecidablePred q] {s t : Finset α}
section
variable [DecidableEq α]

theorem lhs_filter_union (s₁ s₂ : Finset α) : (s₁ ∪ s₂).filter p = s₁.filter p ∪ s₂.filter p := by
  grind

end
end Filter
end Finset
