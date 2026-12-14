import Mathlib.Order.SupClosed

variable {ι : Sort*} {F α β : Type*}
section SemilatticeSup
variable [SemilatticeSup α] [SemilatticeSup β]
section Set
variable {ι : Sort*} {S : Set (Set α)} {f : ι → Set α} {s t : Set α} {a : α}
open Set

theorem IsLowerSet.lhs_supClosed_iff_directedOn (h : IsLowerSet s) :
    SupClosed s ↔ DirectedOn (· ≤ ·) s := by
  refine ⟨SupClosed.directedOn, fun hd a ha b hb ↦ ?_⟩
  have ⟨c, hcs, hac, hbc⟩ := hd a ha b hb
  exact h (sup_le hac hbc) hcs

end Set
end SemilatticeSup
