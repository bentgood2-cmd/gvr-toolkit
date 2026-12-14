import Mathlib.Order.CompleteSublattice

open Function Set
variable (α β : Type*) [CompleteLattice α] [CompleteLattice β] (f : CompleteLatticeHom α β)
variable {α β}
namespace CompleteSublattice
variable {L : CompleteSublattice α}

theorem lhs_top_mem : ⊤ ∈ L := by simpa using! L.sInfClosed' <| empty_subset _

end CompleteSublattice
