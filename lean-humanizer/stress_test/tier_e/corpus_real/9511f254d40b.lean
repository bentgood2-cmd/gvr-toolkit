import Mathlib.Topology.Maps.Basic

open Set Filter Function
open TopologicalSpace Topology Filter
variable {X : Type*} {Y : Type*} {Z : Type*} {ι : Type*} {f : X → Y} {g : Y → Z}
namespace Topology
section IsInducing
variable [TopologicalSpace Y]
variable [TopologicalSpace X]
variable [TopologicalSpace Z]
namespace IsInducing

theorem lhs_continuous_iff (hg : IsInducing g) :
    Continuous f ↔ Continuous (g ∘ f) := by
  simp_rw [continuous_iff_continuousAt, hg.continuousAt_iff]

end IsInducing
end IsInducing
end Topology
