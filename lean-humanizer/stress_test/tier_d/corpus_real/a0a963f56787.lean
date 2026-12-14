import Mathlib.Topology.Order.LowerUpperTopology

open Set TopologicalSpace Topology
namespace Topology
variable {α β : Type*}
namespace WithLower
section Preorder
variable [Preorder α] {s : Set α}
end Preorder
end WithLower
namespace WithUpper
section Preorder
variable [Preorder α] {s : Set α}
end Preorder
end WithUpper
namespace IsLower
section Preorder
variable (α)
variable [Preorder α] [TopologicalSpace α] [IsLower α] {s : Set α}
variable {α}
end Preorder
section PartialOrder
variable [PartialOrder α] [TopologicalSpace α] [IsLower α]
end PartialOrder
section LinearOrder
variable [LinearOrder α] [TopologicalSpace α] [IsLower α]
end LinearOrder
section CompleteLinearOrder
variable [CompleteLinearOrder α] [t : TopologicalSpace α] [IsLower α]
end CompleteLinearOrder
end IsLower
namespace IsUpper
section Preorder
variable (α)
variable [Preorder α] [TopologicalSpace α] [IsUpper α] {s : Set α}
variable {α}
end Preorder
section PartialOrder
variable [PartialOrder α] [TopologicalSpace α] [IsUpper α]
end PartialOrder
section LinearOrder
variable [LinearOrder α] [TopologicalSpace α] [IsUpper α]
end LinearOrder
section CompleteLinearOrder
variable [CompleteLinearOrder α] [t : TopologicalSpace α] [IsUpper α]
end CompleteLinearOrder
end IsUpper
section LinearOrder
variable (α : Type*) [LinearOrder α]

theorem lhs_lower_inf_upper_eq_preorderTopology :
    Topology.lower α ⊓ Topology.upper α = Preorder.topology α := by
  unfold Topology.lower Topology.upper Preorder.topology
  simp [generateFrom_union, Set.ofPred_or, exists_or, eq_comm, or_comm]

end LinearOrder
end Topology
