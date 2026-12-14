import Mathlib.MeasureTheory.VectorMeasure.Decomposition.Lebesgue

noncomputable section
open scoped MeasureTheory NNReal ENNReal
open Set
variable {α : Type*} {m : MeasurableSpace α} {μ : MeasureTheory.Measure α}
namespace MeasureTheory
namespace SignedMeasure
open Measure
section
end
variable {s t : SignedMeasure α}
variable (s μ)
variable {s μ}

theorem lhs_rnDeriv_smul (s : SignedMeasure α) (μ : Measure α) [s.HaveLebesgueDecomposition μ] (r : ℝ) :
    (r • s).rnDeriv μ =ᵐ[μ] r • s.rnDeriv μ := by
  refine
    Integrable.ae_eq_of_withDensityᵥ_eq (integrable_rnDeriv _ _)
      ((integrable_rnDeriv _ _).smul r) ?_
  rw [withDensityᵥ_smul (rnDeriv s μ) r, ← add_right_inj ((r • s).singularPart μ),
    singularPart_add_withDensity_rnDeriv_eq, singularPart_smul, ← smul_add,
    singularPart_add_withDensity_rnDeriv_eq]

end SignedMeasure
end MeasureTheory
end
