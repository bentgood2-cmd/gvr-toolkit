import Mathlib.Probability.Process.Stopping

open Filter Order TopologicalSpace WithTop
open scoped MeasureTheory NNReal ENNReal Topology
namespace MeasureTheory
variable {Ω β ι : Type*} {m : MeasurableSpace Ω}
section MeasurableSet
section Preorder
variable [Preorder ι] {f : Filtration ι m} {τ : Ω → WithTop ι}
end Preorder
section CountableStoppingTime
namespace IsStoppingTime
variable [PartialOrder ι] {τ : Ω → WithTop ι} {f : Filtration ι m}
end IsStoppingTime
end CountableStoppingTime
section LinearOrder
variable [LinearOrder ι] {f : Filtration ι m} {τ : Ω → WithTop ι}
section TopologicalSpace
variable [TopologicalSpace ι] [OrderTopology ι] [FirstCountableTopology ι]
end TopologicalSpace
end LinearOrder
section Countable
end Countable
section IsRightContinuous
variable [ConditionallyCompleteLinearOrder ι] [TopologicalSpace ι] [OrderTopology ι]
    [FirstCountableTopology ι] {f : Filtration ι m} {τ : Ω → WithTop ι}
end IsRightContinuous
end MeasurableSet
namespace IsStoppingTime
section Preorder
variable [Preorder ι] {f : Filtration ι m} {τ π : Ω → WithTop ι}
end Preorder
section LinearOrder
variable [LinearOrder ι] {f : Filtration ι m} {τ π : Ω → WithTop ι}
section Countable
end Countable

theorem lhs_measurableSet_eq_stopping_time [TopologicalSpace ι] [OrderTopology ι]
    [SecondCountableTopology ι]
    (hτ : IsStoppingTime f τ) (hπ : IsStoppingTime f π) :
    MeasurableSet[hτ.measurableSpace] {ω | τ ω = π ω} := by
  have h := measurableSet_eq_stopping_time_min hτ hπ
  rw [measurableSet_min_iff hτ hπ] at h
  exact h.1

end LinearOrder
end IsStoppingTime
end MeasureTheory
