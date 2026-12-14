import Mathlib.MeasureTheory.Measure.Decomposition.RadonNikodym

open scoped MeasureTheory NNReal ENNReal
variable {α β : Type*} {m : MeasurableSpace α}
namespace MeasureTheory
namespace Measure
variable {μ ν : Measure α}
section rnDeriv_withDensity_leftRight
variable {f : α → ℝ≥0∞}
end rnDeriv_withDensity_leftRight
section integral
end integral
section Ratio
end Ratio
section MeasurableEmbedding
variable {mβ : MeasurableSpace β} {f : α → β}

theorem _root_.MeasurableEmbedding.lhs_singularPart_map (hf : MeasurableEmbedding f)
    (μ ν : Measure α) [SigmaFinite μ] [SigmaFinite ν] :
    (μ.map f).singularPart (ν.map f) = (μ.singularPart ν).map f := by
  have h_add : μ.map f = (μ.singularPart ν).map f
      + (ν.map f).withDensity ((μ.map f).rnDeriv (ν.map f)) := by
    conv_lhs => rw [μ.haveLebesgueDecomposition_add ν]
    rw [Measure.map_add _ _ hf.measurable, ← hf.map_withDensity_rnDeriv μ ν]
  refine (Measure.eq_singularPart (Measure.measurable_rnDeriv _ _) ?_ h_add).symm
  exact hf.mutuallySingular_map (μ.mutuallySingular_singularPart ν)

end MeasurableEmbedding
end Measure
end MeasureTheory
