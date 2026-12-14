import Mathlib.Order.CompleteBooleanAlgebra

open Function Set
universe u v w w'
variable {α : Type u} {β : Type v} {ι : Sort w} {κ : ι → Sort w'}
open Order
namespace Order.Frame.MinimalAxioms
variable (s : Set α) (a b : α)
section
variable [CompleteLattice α] (minAx : MinimalAxioms α)
end
end MinimalAxioms
namespace Order.Coframe
end Order.Coframe
namespace CompleteDistribLattice.MinimalAxioms
variable [CompleteLattice α] (minAx : MinimalAxioms α)
end MinimalAxioms
namespace CompletelyDistribLattice.MinimalAxioms
end MinimalAxioms
section Frame
variable [Frame α] {s t : Set α} {a b c d : α}

theorem lhs_biSup_inter_of_pairwise_disjoint {ι : Type*} {f : ι → α}
    (h : Pairwise (Disjoint on f)) (s t : Set ι) :
    (⨆ i ∈ (s ∩ t), f i) = (⨆ i ∈ s, f i) ⊓ (⨆ i ∈ t, f i) := by
  rw [biSup_inf_biSup]
  refine le_antisymm
    (iSup₂_le fun i ⟨his, hit⟩ ↦ le_iSup₂_of_le ⟨i, i⟩ ⟨his, hit⟩ (le_inf le_rfl le_rfl))
    (iSup₂_le fun ⟨i, j⟩ ⟨his, hjs⟩ ↦ ?_)
  by_cases hij : i = j
  · exact le_iSup₂_of_le i ⟨his, hij ▸ hjs⟩ inf_le_left
  · simp [h hij |>.eq_bot]

end Frame
