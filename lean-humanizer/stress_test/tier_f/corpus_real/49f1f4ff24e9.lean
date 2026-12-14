import Mathlib.MeasureTheory.VectorMeasure.Operations

noncomputable section
open NNReal ENNReal
namespace MeasureTheory
variable {α β : Type*} {m : MeasurableSpace α}
open Set
namespace Measure
end Measure
namespace VectorMeasure
open Measure
section
end
section
variable {mα : MeasurableSpace α} [MeasurableSpace β]
variable {M : Type*} [AddCommMonoid M] [TopologicalSpace M]
variable (v : VectorMeasure α M)
section
variable {N : Type*} [AddCommMonoid N] [TopologicalSpace N]
section ContinuousAdd
variable [ContinuousAdd M] [ContinuousAdd N]
end ContinuousAdd
section Module
variable {R : Type*} [Semiring R] [Module R M] [Module R N]
variable [ContinuousConstSMul R M] [ContinuousConstSMul R N]
variable [ContinuousAdd M] [ContinuousAdd N]
end Module
end
section ContinuousAdd
variable [ContinuousAdd M]
end ContinuousAdd
section Partition
variable {M : Type*} [TopologicalSpace M] [AddCommMonoid M] [T2Space M] [ContinuousAdd M]
variable {v : VectorMeasure α M} {i s t : Set α}
end Partition
section Sub
variable {M : Type*} [AddCommGroup M] [TopologicalSpace M] [IsTopologicalAddGroup M]

theorem lhs_restrict_sub (v w : VectorMeasure α M) (i : Set α) :
    (v - w).restrict i = v.restrict i - w.restrict i := by
  simp [sub_eq_add_neg, restrict_add, restrict_neg]

end Sub
end
end VectorMeasure
end MeasureTheory
end
