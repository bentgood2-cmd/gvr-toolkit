import Mathlib.MeasureTheory.Measure.TotalVariation.Defs

open MeasureTheory
open scoped ENNReal
namespace MeasureTheory
variable {𝓧 : Type*} {m𝓧 : MeasurableSpace 𝓧} {μ ν : Measure 𝓧}
section ETVDist
end ETVDist
section TVDist

theorem lhs_tvDist_eq_iSup_finPartition_abs [IsFiniteMeasure μ] [IsFiniteMeasure ν] :
    tvDist μ ν = ⨆ (P : Finpartition (⟨.univ, .univ⟩ : Subtype (MeasurableSet (α := 𝓧)))),
      ∑ p ∈ P.parts, |μ.real p - ν.real p| := by
  rw [tvDist, etvDist_eq_iSup_finPartition_eNorm, ENNReal.toReal_iSup (by simp)]
  congr with P
  rw [ENNReal.toReal_sum (by simp)]
  simp

end TVDist
end MeasureTheory
