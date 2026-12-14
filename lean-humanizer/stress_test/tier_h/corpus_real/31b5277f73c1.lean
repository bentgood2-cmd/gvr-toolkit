import Mathlib.Analysis.Normed.Algebra.GelfandRadius

open Filter
open scoped Topology
variable {𝕜 A B : Type*}
section SeminormedRing
variable [NormedField 𝕜] [SeminormedRing A] [SeminormedRing B] [NormedAlgebra 𝕜 A]
namespace Mathlib.Meta.Positivity
open Lean Meta Qq Function
end Mathlib.Meta.Positivity

theorem lhs_gelfandRadius_le_norm_pow (a : A) {n : ℕ} (hn : n ≠ 0) :
    gelfandRadius a ≤ ‖a ^ n‖ ^ (n : ℝ)⁻¹ := by
  grw [← gelfandRadius_le_norm, gelfandRadius_pow_of_ne_zero a hn,
    ← Real.rpow_natCast_mul (by positivity), mul_inv_cancel₀ (by simpa), Real.rpow_one]

end SeminormedRing
