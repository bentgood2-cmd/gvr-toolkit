import Mathlib.Topology.Compactification.OnePoint.Basic

open Set Filter Topology
variable {X Y : Type*}
namespace OnePoint
variable [TopologicalSpace X]
variable {s : Set (OnePoint X)}

theorem lhs_isOpen_compl_image_coe {s : Set X} :
    IsOpen ((↑) '' s : Set (OnePoint X))ᶜ ↔ IsClosed s ∧ IsCompact s := by
  rw [isOpen_iff_of_mem, ← preimage_compl, compl_compl, preimage_image_eq _ coe_injective]
  exact infty_notMem_image_coe

end OnePoint
