import Mathlib.MeasureTheory.Measure.Comap

set_option doc.verso true
set_option doc.verso.suggestions false
open Function Set Filter
open scoped ENNReal
noncomputable section
namespace MeasureTheory
namespace Measure
variable {α β γ : Type*} {s : Set α}
variable {mα : MeasurableSpace α} {mβ : MeasurableSpace β} {mγ : MeasurableSpace γ}
  {f : α → β} {g : β → γ}

theorem lhs_comap_apply_le (f : α → β) (μ : Measure β) (hs : NullMeasurableSet s (μ.comap f)) :
    μ.comap f s ≤ μ (f '' s) := by
  by_cases hf : Injective f ∧ ∀ t, MeasurableSet t → NullMeasurableSet (f '' t) μ
  · rw [comap_apply₀ _ _ hf.1 hf.2 hs]
  · simp [comap_undef hf]

end Measure
end MeasureTheory
end
