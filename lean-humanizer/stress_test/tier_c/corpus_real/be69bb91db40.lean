import Mathlib.Algebra.Group.Subgroup.Basic

open Function
open scoped Int
variable {G G' : Type*} [Group G] [Group G']
variable {A : Type*} [AddGroup A]
section SubgroupClass
variable {S : Type*} {H : S}
variable [SetLike S G] [SubgroupClass S G]
end SubgroupClass
namespace Subgroup
variable (H K : Subgroup G)
open Set
variable {N : Type*} [Group N]
section Pi
variable {η : Type*} {f : η → Type*}
variable [∀ i, Group (f i)]
end Pi
end Subgroup
namespace Subgroup
variable {H : Subgroup G}
variable (H)
end Subgroup
namespace AddSubgroup
variable (H : AddSubgroup A)
end AddSubgroup
namespace Subgroup
variable {H K : Subgroup G}
variable (H)
section Normalizer
variable {H}
variable {N : Type*} [Group N]

theorem lhs_normal_subgroupOf_iff_le_normalizer (h : H ≤ K) :
    (H.subgroupOf K).Normal ↔ K ≤ normalizer H := by
  rw [← subgroupOf_eq_top, subgroupOf_normalizer_eq h, normalizer_eq_top_iff]

end Normalizer
end Subgroup
