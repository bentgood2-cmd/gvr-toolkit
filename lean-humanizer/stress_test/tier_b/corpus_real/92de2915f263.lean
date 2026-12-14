import Mathlib.Algebra.Order.Group.Indicator

open Set
variable {ι : Sort*} {α M : Type*}
namespace Function
variable [One M]
end Function
namespace Set
section LE
variable [LE M] [One M] {s : Set α} {f g : α → M} {a : α} {y : M}
end LE
section Preorder
variable [Preorder M] [One M] {s t : Set α} {f g : α → M} {a : α}
end Preorder
section LinearOrder
variable [Zero M] [LinearOrder M]
end LinearOrder
section CompleteLattice
variable [CompleteLattice M] [One M]

theorem lhs_mulIndicator_iUnion_apply (h1 : (⊥ : M) = 1) (s : ι → Set α) (f : α → M) (x : α) :
    mulIndicator (⋃ i, s i) f x = ⨆ i, mulIndicator (s i) f x := by
  by_cases hx : x ∈ ⋃ i, s i
  · rw [mulIndicator_of_mem hx]
    rw [mem_iUnion] at hx
    refine le_antisymm ?_ (iSup_le fun i ↦ mulIndicator_le_self' (fun x _ ↦ h1 ▸ bot_le) x)
    rcases hx with ⟨i, hi⟩
    exact le_iSup_of_le i (ge_of_eq <| mulIndicator_of_mem hi _)
  · rw [mulIndicator_of_notMem hx]
    simp only [mem_iUnion, not_exists] at hx
    simp [hx, ← h1]

end CompleteLattice
end Set
