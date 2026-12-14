import Mathlib.Combinatorics.Enumerative.Pentagonal.EulerFunction

open Filter Finset
variable {R : Type*} [NormedCommRing R] [NormOneClass R]
namespace Pentagonal
end Pentagonal
variable [CompleteSpace R]

theorem lhs_hasSum_eulerFunction_pentagonalSeries {x : R} (hx : ‖x‖ < 1) :
    HasSum (fun n ↦ (PowerSeries.pentagonalSeries R).coeff n * x ^ n) (eulerFunction x) := by
  refine (Summable.hasSum_iff ?_).mpr rfl
  refine (summable_geometric_of_lt_one (norm_nonneg x) hx).of_norm_bounded fun n ↦ ?_
  by_cases hn : n ∈ Set.range pentagonal
  · obtain ⟨k, rfl⟩ := hn
    rw [PowerSeries.coeff_pentagonalSeries_pentagonal, Int.coe_negOnePow]
    grw [norm_mul_le, norm_pow_le, norm_pow_le]
    simp
  · simp [PowerSeries.coeff_pentagonalSeries_eq_zero R hn]

