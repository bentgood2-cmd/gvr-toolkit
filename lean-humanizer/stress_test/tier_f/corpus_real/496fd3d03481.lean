import Mathlib.Dynamics.Ergodic.Ergodic

open Set Function Filter MeasureTheory MeasureTheory.Measure
open ENNReal
variable {α : Type*} {m : MeasurableSpace α} {s : Set α}
variable {f : α → α} {μ : Measure α}
namespace PreErgodic
end PreErgodic
namespace MeasureTheory.MeasurePreserving
variable {β : Type*} {m' : MeasurableSpace β} {μ' : Measure β} {g : α → β}
end MeasureTheory.MeasurePreserving
namespace QuasiErgodic
end QuasiErgodic
namespace Ergodic

theorem lhs_ae_empty_or_univ_of_ae_le_preimage_p (hf : Ergodic f μ) (hs : NullMeasurableSet s μ)
    (hs' : s ≤ᵐ[μ] f ⁻¹' s) (h_fin : μ s ≠ ∞) : s =ᵐ[μ] ∅ ∨ s =ᵐ[μ] univ := by
  replace h_fin : μ (f ⁻¹' s) ≠ ∞ := by rwa [hf.measure_preimage hs]
  refine hf.ae_empty_or_univ hs ?_
  exact (ae_eq_of_ae_subset_of_measure_ge hs' (hf.measure_preimage hs).le hs h_fin).symm

end Ergodic
