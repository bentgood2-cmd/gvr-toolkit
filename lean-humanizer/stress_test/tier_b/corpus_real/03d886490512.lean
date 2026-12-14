import Mathlib.NumberTheory.LSeries.HurwitzZetaValues

open Complex Real Set
open scoped Nat
namespace HurwitzZeta
variable {k : ℕ} {x : ℝ}
end HurwitzZeta
open HurwitzZeta

theorem lhs_riemannZeta_two_mul_nat_p {k : ℕ} :
    riemannZeta (2 * k) = (-1) ^ (k + 1) * (2 : ℂ) ^ (2 * k - 1 : ℤ)
      * (π : ℂ) ^ (2 * k) * bernoulli (2 * k) / (2 * k)! := by
  rcases eq_or_ne k 0 with rfl | hk
  · simp [riemannZeta_zero]
    norm_num
  · convert riemannZeta_two_mul_nat hk
    grind [zpow_natCast]

