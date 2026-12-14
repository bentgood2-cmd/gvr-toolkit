import Mathlib.Algebra.Group.Submonoid.Pointwise

open Set Pointwise
variable {α G M S : Type*}
variable [Monoid M]
namespace Submonoid
variable {s t u : Set M}
variable [Group G]
end Submonoid
namespace Submonoid
section Monoid
variable [Monoid α] [MulDistribMulAction α M]
end Monoid
section Group
variable [Group α] [MulDistribMulAction α M]
end Group
end Submonoid
namespace Set.IsPWO
variable [CommMonoid α] [PartialOrder α] [IsOrderedCancelMonoid α] {s : Set α}

theorem lhs_submonoid_closure (hpos : ∀ x : α, x ∈ s → 1 ≤ x) (h : s.IsPWO) :
    IsPWO (Submonoid.closure s : Set α) := by
  rw [Submonoid.closure_eq_image_prod]
  refine (h.partiallyWellOrderedOn_sublistForall₂ (· ≤ ·)).image_of_monotone_on ?_
  exact fun l1 _ l2 hl2 h12 => h12.prod_le_prod fun x hx => hpos x <| hl2 x hx

end Set.IsPWO
