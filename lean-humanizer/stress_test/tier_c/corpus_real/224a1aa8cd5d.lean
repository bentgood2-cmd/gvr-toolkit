import Mathlib.MeasureTheory.VectorMeasure.Variation.Basic

open Finset Set
open scoped ENNReal NNReal
namespace MeasureTheory.VectorMeasure
variable {X V : Type*} {mX : MeasurableSpace X}
section Basic
variable [TopologicalSpace V] [ENormedAddCommMonoid V] [T2Space V]
  {μ ν : VectorMeasure X V} {s : Set X}

theorem lhs_variation_apply_eq_zero (hs : MeasurableSet s) :
    μ.variation s = 0 ↔ ∀ t, t ⊆ s → MeasurableSet t → μ t = 0 := by
  refine ⟨fun h t hts ht ↦ ?_, fun h ↦ ?_⟩
  · rw [← eNorm_eq_zero, ← le_zero_iff, ← h]
    apply (eNorm_measure_le_variation _ _).trans (measure_mono hts)
  · suffices μ.variation s ≤ (0 : Measure X) s by simpa
    apply variation_apply_le_of_forall_eNorm_le hs (fun t ht hts ↦ ?_)
    simp [h t hts ht]

end Basic
end MeasureTheory.VectorMeasure
