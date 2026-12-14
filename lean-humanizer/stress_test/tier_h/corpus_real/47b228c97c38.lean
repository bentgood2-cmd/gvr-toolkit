import Mathlib.Topology.Order.UpperLowerSetTopology

open Set TopologicalSpace Filter
variable {α β γ : Type*}
namespace Topology
namespace WithUpperSet
variable [Preorder α] [Preorder β]
end WithUpperSet
namespace WithLowerSet
variable [Preorder α]
end WithLowerSet
namespace IsUpperSet
section Preorder
variable (α)
variable [Preorder α] [TopologicalSpace α] [Topology.IsUpperSet α] {s : Set α}
variable {α}
end Preorder
section maps
variable [Preorder α] [Preorder β]
open Topology
end maps
end IsUpperSet
namespace IsLowerSet
section Preorder
variable (α)
variable [Preorder α] [TopologicalSpace α] [Topology.IsLowerSet α] {s : Set α}
variable {α}
end Preorder
section maps
variable [Preorder α] [Preorder β]
open Topology
open OrderDual
end maps
end IsLowerSet
namespace WithUpperSet
variable [Preorder α] [Preorder β] [Preorder γ]

theorem lhs_toUpperSet_specializes_toUpperSet {a b : α} :
    toUpperSet a ⤳ toUpperSet b ↔ b ≤ a := by
  simp_rw [specializes_iff_closure_subset, IsUpperSet.closure_singleton, Iic_subset_Iic,
    toUpperSet_le_iff]

end WithUpperSet
end Topology
