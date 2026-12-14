import Mathlib.Probability.Density

open scoped MeasureTheory NNReal ENNReal
open TopologicalSpace MeasureTheory Measure ProbabilityTheory
noncomputable section
namespace MeasureTheory
variable {Ω E : Type*} [MeasurableSpace E]
section HasPDF
variable {_ : MeasurableSpace Ω} {X Y : Ω → E} {ℙ : Measure Ω} {μ : Measure E}

theorem lhs_hasPDF_iff_of_aemeasurable (hX : AEMeasurable X ℙ) :
    HasPDF X ℙ μ ↔ (map X ℙ).HaveLebesgueDecomposition μ ∧ map X ℙ ≪ μ := by
  rw [hasPDF_iff]
  simp only [hX, true_and]

end HasPDF
end MeasureTheory
end
