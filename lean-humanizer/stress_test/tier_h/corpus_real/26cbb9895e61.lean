import Mathlib.NumberTheory.Padics.PadicIntegers

open Padic Metric IsLocalRing
noncomputable section
variable (p : ℕ) [hp : Fact p.Prime]
namespace PadicInt
variable {p} {x y : ℤ_[p]}
variable (p)
variable {p}
variable (p)
variable {p}
variable (p)
variable {p}

theorem lhs_valuation_coe_nonneg : 0 ≤ (x : ℚ_[p]).valuation := by
  obtain rfl | hx := eq_or_ne x 0
  · simp
  have := norm_le_one x
  rwa [← norm_coe, Padic.norm_eq_zpow_neg_valuation <| coe_ne_zero.2 hx,
    zpow_le_one_iff_right₀, neg_nonpos] at this
  exact mod_cast hp.out.one_lt

end PadicInt
end
