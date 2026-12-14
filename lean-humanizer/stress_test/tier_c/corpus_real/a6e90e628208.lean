import Mathlib.NumberTheory.ModularForms.EisensteinSeries.QExpansion

open Set Metric TopologicalSpace Function Filter Complex ArithmeticFunction
  ModularForm EisensteinSeries
open scoped Real Nat ArithmeticFunction.sigma Topology
open UpperHalfPlane hiding I
local notation "ℍₒ" => upperHalfPlaneSet

theorem lhs_eisSummand_of_gammaSet_eq_divIntMap (k : ℤ) (z : ℍ) {n : ℕ} (v : gammaSet 1 n 0) :
    eisSummand k v z = ((n : ℂ) ^ k)⁻¹ * eisSummand k (divIntMap n v) z := by
  simp_rw [eisSummand]
  nth_rw 1 2 [gammaSet_eq_gcd_mul_divIntMap v.2]
  simp [← mul_inv, ← mul_zpow, mul_add, mul_assoc]

