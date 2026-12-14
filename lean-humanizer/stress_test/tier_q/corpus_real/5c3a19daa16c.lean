import Mathlib.Data.Set.Finite.Lattice

open Set Function
universe u v w x
variable {α : Type u} {β : Type v} {ι : Sort w}
namespace Set
section FintypeInstances
end FintypeInstances
end Set
namespace Finite.Set
end Finite.Set
namespace Set
section SetFiniteConstructors
section preimage
variable {f : α → β} {s : Set β}
end preimage
end SetFiniteConstructors
variable {s t : Set α}
section
variable [Preorder α] [IsDirectedOrder α] [Nonempty α] {s : Set α}

theorem Finite.lhs_bddAbove_biUnion {I : Set β} {S : β → Set α} (H : I.Finite) :
    BddAbove (⋃ i ∈ I, S i) ↔ ∀ i ∈ I, BddAbove (S i) := by
  induction I, H using Set.Finite.induction_on with
  | empty => simp only [biUnion_empty, bddAbove_empty, forall_mem_empty]
  | insert _ _ hs => simp only [biUnion_insert, forall_mem_insert, bddAbove_union, hs]

end
end Set
