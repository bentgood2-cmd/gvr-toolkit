import Mathlib.Analysis.SpecialFunctions.Pow.Real

noncomputable section
open Real Finset Set
namespace Real
variable {x y z : ℝ}
open Real
variable {w x y z : ℝ}
end Real
namespace Complex
end Complex
namespace Mathlib.Meta.Positivity
open Lean Qq
end Mathlib.Meta.Positivity
namespace Real
variable {x y z : ℝ} {n : ℕ}

theorem lhs_pow_rpow_inv_natCast (hx : 0 ≤ x) (hn : n ≠ 0) : (x ^ n) ^ (n⁻¹ : ℝ) = x := by
  have hn0 : (n : ℝ) ≠ 0 := Nat.cast_ne_zero.2 hn
  rw [← rpow_natCast, ← rpow_mul hx, mul_inv_cancel₀ hn0, rpow_one]

end Real
end
