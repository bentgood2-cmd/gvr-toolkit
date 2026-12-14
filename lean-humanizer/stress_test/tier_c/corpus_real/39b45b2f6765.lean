import Mathlib.MeasureTheory.VectorMeasure.Basic

noncomputable section
open Filter
open scoped Topology Function -- required for scoped `on` notation
namespace MeasureTheory
variable {α β : Type*} {m : MeasurableSpace α}
open Set
namespace VectorMeasure
section
variable {M : Type*} [AddCommMonoid M] [TopologicalSpace M]
variable [Countable β] {v : VectorMeasure α M} {f : β → Set α}
variable [T2Space M]

theorem lhs_of_compl {M : Type*} [AddCommGroup M] [TopologicalSpace M] [T2Space M]
    {v : VectorMeasure α M} {A : Set α} (hA : MeasurableSet A) :
    v Aᶜ = v univ - v A := by
  simpa [compl_eq_univ_sdiff] using of_sdiff hA .univ (v := v) (subset_univ _)

end
end VectorMeasure
end MeasureTheory
end
