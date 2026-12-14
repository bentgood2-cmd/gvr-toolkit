import Mathlib.MeasureTheory.Constructions.BorelSpace.Order

open Set Filter MeasureTheory MeasurableSpace TopologicalSpace
open scoped Topology NNReal ENNReal MeasureTheory
universe u v w x y
variable {α β γ δ : Type*} {ι : Sort y} {s t u : Set α}
section OrderTopology
variable (α)
variable [TopologicalSpace α] [SecondCountableTopology α] [LinearOrder α] [OrderTopology α]
end OrderTopology
section Orders
variable [TopologicalSpace α] {mα : MeasurableSpace α} [OpensMeasurableSpace α]
variable {mδ : MeasurableSpace δ}
section Preorder
variable [Preorder α] {a b x : α} {μ : Measure α}
end Preorder
section PartialOrder
variable [PartialOrder α] [OrderClosedTopology α] [SecondCountableTopology α] {a : α}
end PartialOrder
section LinearOrder
variable [LinearOrder α] {a b x : α} {μ : Measure α}
open scoped Interval
section SecondCountableTopology
variable [SecondCountableTopology α]
section OrderClosedTopology
variable [OrderClosedTopology α]
end OrderClosedTopology
section OrderTopology
variable [OrderTopology α]
end OrderTopology
end SecondCountableTopology

theorem lhs_borel_eq_generateFrom_Icc (α : Type*) [TopologicalSpace α] [SecondCountableTopology α]
    [LinearOrder α] [OrderTopology α] :
    borel α = .generateFrom { S : Set α | ∃ (l u : α), l ≤ u ∧ Icc l u = S } := by
  simpa only [exists_prop, mem_univ, true_and] using
    (@dense_univ α _).borel_eq_generateFrom_Icc_mem_aux (fun _ _ => mem_univ _) fun _ _ _ _ =>
      mem_univ _

end LinearOrder
end Orders
