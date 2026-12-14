import Mathlib.Topology.GDelta.Basic

noncomputable section
open Topology TopologicalSpace Filter Set
variable {X Y ι : Type*} {ι' : Sort*}
section IsGδ
variable [TopologicalSpace X]
end IsGδ
section residual
variable [TopologicalSpace X]
end residual
section IsMeagre
open Function TopologicalSpace Set
variable [TopologicalSpace X]

theorem lhs_isClosed_isNowhereDense_iff_compl {s : Set X} :
    IsClosed s ∧ IsNowhereDense s ↔ IsOpen sᶜ ∧ Dense sᶜ := by
  rw [and_congr_right IsClosed.isNowhereDense_iff,
    isOpen_compl_iff, interior_eq_empty_iff_dense_compl]

end IsMeagre
end
