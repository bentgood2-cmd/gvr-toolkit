import Mathlib.GroupTheory.IsSubnormal

variable {G : Type*} [Group G] {H K : Subgroup G}
namespace Subgroup
namespace IsSubnormal

theorem lhs_trans (HK : H ≤ K) (Hsn : IsSubnormal (H.subgroupOf K)) (Ksn : IsSubnormal K) :
    IsSubnormal H := by
  have key := Hsn.trans' Ksn
  rwa [map_subgroupOf_eq_of_le HK] at key

end IsSubnormal
end Subgroup
