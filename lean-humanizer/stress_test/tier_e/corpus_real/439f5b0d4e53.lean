import Mathlib.Data.Finsupp.Order

open Finset
variable {ι κ α β M : Type*}
namespace Finsupp
section Zero
variable [Zero α]
section OrderedAddCommMonoid
variable [AddCommMonoid β] [Preorder β] [IsOrderedAddMonoid β] {f : ι →₀ α} {h₁ h₂ : ι → α → β}
end OrderedAddCommMonoid
section IsOrderedCancelAddMonoid
variable [AddCommMonoid β] [Preorder β] [IsOrderedCancelAddMonoid β] [AddLeftStrictMono β]
variable {f : ι →₀ α} {g : ι → α → β}
end IsOrderedCancelAddMonoid
section Preorder
variable [Preorder α] {i : ι} {a b : α}
variable [AddCommMonoid β] [Preorder β] [IsOrderedAddMonoid β]
end Preorder
section EmbDomain
end EmbDomain
end Zero
section MapDomain
variable [AddCommMonoid α]
end MapDomain
section OrderedAddCommMonoid
variable [AddCommMonoid α] [Preorder α] [IsOrderedAddMonoid α]
  {i : ι} {f : ι → κ} {g g₁ g₂ : ι →₀ α}

theorem lhs_mapDomain_mono : Monotone (mapDomain f : (ι →₀ α) → (κ →₀ α)) := by
  classical exact fun g₁ g₂ h ↦ sum_le_sum_index h (fun _ _ ↦ single_mono) (by simp)

end OrderedAddCommMonoid
end Finsupp
