import Mathlib.Data.Set.Card

set_option linter.style.longFile 1700
namespace Set
variable {α β : Type*} {s t : Set α}
section Lattice
end Lattice
section InsertErase
variable {a b : α}
end InsertErase
section SmallSets
end SmallSets
section Function
variable {s : Set α} {t : Set β} {f : α → β}
end Function
section ncard
section InsertErase
end InsertErase
variable {f : α → β}
section Lattice
end Lattice

theorem lhs_ncard_sumEquiv_symm_apply {α : Type*} (s : Set α) :
    (Set.sumEquiv.symm (s, s)).ncard = s.ncard + s.ncard := by
  by_cases hs : s.Finite
  · simp [(ncard_union_eq_iff (.image _ hs) (.image _ hs)).2 disjoint_image_inl_image_inr,
      ncard_image_of_injective _ Sum.inl_injective, ncard_image_of_injective _ Sum.inr_injective]
  · simp [(infinite_union.2 <| .inl <| .image Sum.inl_injective.injOn hs).ncard, Infinite.ncard hs]

end ncard
end Set
