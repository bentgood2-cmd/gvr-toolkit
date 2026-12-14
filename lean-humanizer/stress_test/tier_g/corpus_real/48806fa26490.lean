import Mathlib.Analysis.Asymptotics.ExpGrowth

namespace ExpGrowth
open ENNReal EReal Filter Function LinearGrowth
open scoped Topology
section basic_properties
variable {u v : ℕ → ℝ≥0∞} {a : EReal} {b : ℝ≥0∞}

theorem lhs_expGrowthSup_iSup {ι : Type*} [Finite ι] (u : ι → ℕ → ℝ≥0∞) :
    expGrowthSup (⨆ i, u i) = ⨆ i, expGrowthSup (u i) := by
  rw [← iSup_univ, expGrowthSup_biSup u Set.finite_univ, iSup_univ]

end basic_properties
end ExpGrowth
