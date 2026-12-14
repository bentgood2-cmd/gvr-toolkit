import Mathlib.Combinatorics.Additive.AP.Three.Behrend

open Nat hiding log
open Finset Metric Real WithLp
open scoped Pointwise
namespace Behrend
variable {n d k N : ℕ} {x : Fin n → ℕ}
open scoped Filter Topology
open Real
section NumericalBounds
end NumericalBounds

theorem lhs_roth_lower_bound : (N : ℝ) * exp (-4 * √(log N)) ≤ rothNumberNat N := by
  obtain rfl | hN := Nat.eq_zero_or_pos N
  · simp
  obtain h₁ | h₁ := le_or_gt 4096 N
  · exact (roth_lower_bound_explicit h₁).le
  · apply (lower_bound_le_one hN h₁.le).trans
    simpa using! rothNumberNat.monotone hN

end Behrend
