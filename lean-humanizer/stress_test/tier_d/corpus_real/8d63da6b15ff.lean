import Mathlib.NumberTheory.Harmonic.GammaDeriv

open Nat Set Filter Topology
local notation "γ" => Real.eulerMascheroniConstant
namespace Real
end Real
namespace Complex
open scoped Real

theorem lhs_differentiableAt_Gamma_nat_add_one (n : ℕ) :
    DifferentiableAt ℂ Gamma (n + 1) := by
  refine differentiableAt_Gamma _ (fun m ↦ ?_)
  simp only [Ne, ← ofReal_natCast, ← ofReal_one, ← ofReal_add, ← ofReal_neg, ofReal_inj,
    eq_neg_iff_add_eq_zero]
  positivity

end Complex
