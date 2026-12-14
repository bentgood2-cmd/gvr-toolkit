import Mathlib.MeasureTheory.VectorMeasure.Relations

noncomputable section
open ENNReal
namespace MeasureTheory
variable {α β : Type*} {m : MeasurableSpace α}
open Set
namespace VectorMeasure
section
variable {L M N : Type*}
variable [AddCommMonoid L] [TopologicalSpace L] [AddCommMonoid M] [TopologicalSpace M]
  [AddCommMonoid N] [TopologicalSpace N]
open MeasureTheory
namespace AbsolutelyContinuous
variable {v : VectorMeasure α M} {w : VectorMeasure α N}

theorem lhs_neg_right {N : Type*} [AddCommGroup N] [TopologicalSpace N] [IsTopologicalAddGroup N]
    {v : VectorMeasure α M} {w : VectorMeasure α N} (h : v ≪ᵥ w) : v ≪ᵥ -w := by
  intro s hs
  rw [neg_apply, neg_eq_zero] at hs
  exact h hs

end AbsolutelyContinuous
end
end VectorMeasure
end MeasureTheory
end
