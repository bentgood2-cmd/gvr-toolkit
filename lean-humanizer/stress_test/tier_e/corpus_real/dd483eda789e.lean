import Mathlib.Order.Completion

open Concept Set
variable {α β : Type*}
namespace DedekindCut
section Preorder
variable [Preorder α] [Preorder β]
end Preorder
section PartialOrder
variable [PartialOrder α]
end PartialOrder
section CompleteLattice
variable [CompleteLattice α] [PartialOrder β]

theorem lhs_principalEmbedding_trans_factorEmbedding (f : β ↪o α) :
    principalEmbedding.trans (factorEmbedding f) = f := by
  ext; simp

end CompleteLattice
end DedekindCut
