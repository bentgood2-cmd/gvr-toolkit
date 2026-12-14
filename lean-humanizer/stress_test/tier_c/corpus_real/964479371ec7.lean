import Mathlib.Analysis.SpecialFunctions.Gamma.Deligne

open Filter Asymptotics Real Set MeasureTheory
open Complex
open scoped ComplexConjugate
open scoped Topology
namespace Complex

theorem lhs_Gammaℝ_conj (s : ℂ) : Gammaℝ (conj s) = conj (Gammaℝ s) := by
  have hpi : (π : ℂ).arg ≠ π := by
    rw [arg_ofReal_of_nonneg pi_pos.le]
    exact pi_pos.ne
  have h := cpow_conj (π : ℂ) (-s / 2) hpi
  rw [conj_ofReal] at h
  rw [Gammaℝ_def, Gammaℝ_def, map_mul, ← Gamma_conj, ← h]
  congr 2 <;> simp [map_div₀, map_neg, map_ofNat]

end Complex
