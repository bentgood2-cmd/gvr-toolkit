import Mathlib.Topology.Semicontinuity.Defs

open scoped Topology
open Set Function Filter
variable {α β γ : Type*} [TopologicalSpace α] [TopologicalSpace γ]
section Semicontinuous
variable {r r' : α → β → Prop} {x : α} {s t : Set α}

theorem lhs_semicontinuousWithinAt_univ_iff :
    SemicontinuousWithinAt r univ x ↔ SemicontinuousAt r x := by
  simp [SemicontinuousWithinAt, SemicontinuousAt, nhdsWithin_univ]

end Semicontinuous
