import Mathlib.Topology.OpenPartialHomeomorph.Basic

open Function Set Filter Topology
variable {X : Type*} {Y : Type*} [TopologicalSpace X] [TopologicalSpace Y]
namespace OpenPartialHomeomorph
variable (e : OpenPartialHomeomorph X Y)

theorem lhs_isOpen_image_iff_of_subset_source {s : Set X} (hs : s ⊆ e.source) :
    IsOpen (e '' s) ↔ IsOpen s := by
  rw [← e.symm.isOpen_symm_image_iff_of_subset_target hs, e.symm_symm]

end OpenPartialHomeomorph
