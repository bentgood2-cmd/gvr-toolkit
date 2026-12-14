import Mathlib.Order.Cofinal

open Set
variable {α β : Type*}
section LE
variable [LE α]
end LE
section Preorder
variable [Preorder α] [Preorder β]
end Preorder
section PartialOrder
variable [PartialOrder α]
variable [IsDirectedOrder α]

theorem IsCofinal.lhs_inter_of_isUpperSet_left {s t : Set α} (hs : IsCofinal s) (ht : IsUpperSet t)
    (ht₀ : t.Nonempty) : IsCofinal (t ∩ s) := by
  intro y
  obtain ⟨x, hx⟩ := ht₀
  obtain ⟨m, hxm, hym⟩ := exists_ge_ge x y
  obtain ⟨z, hz, hyz⟩ := hs m
  exact ⟨z, ⟨ht (hxm.trans hyz) hx, hz⟩, hym.trans hyz⟩

end PartialOrder
