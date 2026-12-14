import Mathlib.Topology.Baire.BaireMeasurable

variable (α : Type*) {β : Type*} [TopologicalSpace α] [TopologicalSpace β]
open Topology
section delaborators
open Lean Lean.PrettyPrinter.Delaborator
end delaborators
variable {α}
variable {s t : Set α}
namespace BaireMeasurableSet
end BaireMeasurableSet
open Filter
section Map
open Set
variable {f : α → β}

theorem Homeomorph.lhs_residual_map_eq (h : α ≃ₜ β) : (residual α).map h = residual β := by
  refine le_antisymm (tendsto_residual_of_isOpenMap h.continuous h.isOpenMap) (le_map ?_)
  simp_rw [← preimage_symm]
  exact tendsto_residual_of_isOpenMap h.symm.continuous h.symm.isOpenMap

end Map
