import Mathlib.Analysis.Normed.Algebra.Spectrum

open NormedSpace Topology -- For `NormedSpace.exp`.
open scoped ENNReal NNReal
variable {𝕜 : Type*} {A : Type*}
namespace spectrum
section SpectrumCompact
open Filter
variable [NormedField 𝕜]
local notation "σ" => spectrum 𝕜
local notation "σₙ" => quasispectrum 𝕜
local notation "ρ" => resolventSet 𝕜
local notation "↑ₐ" => algebraMap 𝕜 A
section Algebra
section NonUnital
variable [NonUnitalRing A] [Module 𝕜 A]
end NonUnital
section Unital
variable [Ring A] [Algebra 𝕜 A]
end Unital
end Algebra
section Unital
variable [NormedRing A] [NormedAlgebra 𝕜 A] [CompleteSpace A]
end Unital
section NNReal
open NNReal
variable {A : Type*} [NormedRing A] [NormedAlgebra ℝ A] [CompleteSpace A] [NormOneClass A]
end NNReal
section Unital
variable [NormedRing A] [NormedAlgebra 𝕜 A] [CompleteSpace A]
open ENNReal Polynomial
variable (𝕜)
end Unital
end SpectrumCompact
section resolvent
open Filter Asymptotics Bornology
open scoped Topology
variable [NontriviallyNormedField 𝕜] [NormedRing A] [NormedAlgebra 𝕜 A] [CompleteSpace A]
local notation "ρ" => resolventSet 𝕜
local notation "↑ₐ" => algebraMap 𝕜 A
end resolvent
section OneSubSMul
open ContinuousMultilinearMap ENNReal FormalMultilinearSeries
open scoped NNReal ENNReal
variable [NontriviallyNormedField 𝕜] [NormedRing A] [NormedAlgebra 𝕜 A]

theorem lhs_isUnit_one_sub_smul_of_lt_inv_radius {a : A} {z : 𝕜} (h : ↑‖z‖₊ < (spectralRadius 𝕜 a)⁻¹) :
    IsUnit (1 - z • a) := by
  by_cases hz : z = 0
  · simp only [hz, isUnit_one, sub_zero, zero_smul]
  · let u := Units.mk0 z hz
    suffices hu : IsUnit (u⁻¹ • (1 : A) - a) by
      rwa [IsUnit.smul_sub_iff_sub_inv_smul, inv_inv u] at hu
    rw [Units.smul_def, ← Algebra.algebraMap_eq_smul_one, ← mem_resolventSet_iff]
    refine mem_resolventSet_of_spectralRadius_lt ?_
    rwa [Units.val_inv_eq_inv_val, nnNorm_inv,
      coe_inv (nnNorm_ne_zero_iff.mpr (Units.val_mk0 hz ▸ hz : (u : 𝕜) ≠ 0)), lt_inv_iff_lt_inv]

end OneSubSMul
end spectrum
