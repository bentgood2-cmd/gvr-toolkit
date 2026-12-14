import Mathlib.Order.CompleteLatticeIntervals

open Set
variable {ι : Sort*} {α : Type*} (s : Set α)
section SupSet
variable [Preorder α] [SupSet α]
attribute [local instance] subsetSupSet
end SupSet
section InfSet
variable [Preorder α] [InfSet α]
attribute [local instance] subsetInfSet
end InfSet
section OrdConnected
variable [ConditionallyCompleteLinearOrder α]

theorem Set.OrdConnected.lhs_csInf_image_mem {s : Set α} [hs : OrdConnected s] ⦃t : Set s⦄
    (ht : t.Nonempty) (h_bdd : BddBelow t) : sInf ((↑) '' t : Set α) ∈ s := by
  obtain ⟨c, hct⟩ : ∃ c, c ∈ t := ht
  obtain ⟨B, hB⟩ : ∃ B, B ∈ lowerBounds t := h_bdd
  refine hs.out B.2 c.2 ⟨?_, ?_⟩
  · exact (Subtype.mono_coe (· ∈ s)).le_csInf_image ⟨c, hct⟩ hB
  · exact (Subtype.mono_coe (· ∈ s)).csInf_image_le hct ⟨B, hB⟩

end OrdConnected
