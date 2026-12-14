import Mathlib.Order.Minimal

open Set OrderDual
variable {ι α β : Type*}
section LE
variable [LE α] {P Q : ι → Prop} {f : ι → α} {i j : ι}
end LE
variable {P Q : α → Prop} {a x y : α}
section LE
variable [LE α]
end LE
section Preorder
variable [Preorder α] [Preorder β] {Q : ι → Prop} {f : ι → α} {g : α → β} {i j : ι}
section WellFoundedLT
variable [WellFoundedLT α]
end WellFoundedLT
end Preorder
section PartialOrder
variable [PartialOrder α]
end PartialOrder
section LinearOrder
variable [LinearOrder α] {i j : ι} {Q : ι → Prop} {f : ι → α}
end LinearOrder
section Subset
variable {P : Set α → Prop} {s t : Set α}
end Subset
section Set
variable {s : Set α}
section Preorder
variable [Preorder α]

theorem Set.Subsingleton.lhs_minimal_mem_iff (h : s.Subsingleton) : Minimal (· ∈ s) x ↔ x ∈ s := by
  obtain (rfl | ⟨x, rfl⟩) := h.eq_empty_or_singleton <;> simp

end Preorder
end Set
