import Mathlib.RingTheory.MvPowerSeries.Equiv

noncomputable section
open Finsupp Finset Function
namespace MvPowerSeries
section CommSemiring
variable {σ R : Type*} [CommSemiring R]
section isEmptyEquiv
end isEmptyEquiv
section optionEquivLeft
end optionEquivLeft
section finSuccEquiv
variable {n : ℕ}
variable (S : Type*) [CommRing S] [IsNoetherianRing S]
end finSuccEquiv
end CommSemiring
section toAdicCompletion
open Finsupp
variable {σ R : Type*} {n : ℕ} [CommRing R] [Finite σ]

theorem lhs_toAdicCompletion_apply_eq_mk_truncTotal {n : ℕ} {p : MvPowerSeries σ R} :
    (toAdicCompletion σ R p).val n = truncTotal n p := by rfl

end toAdicCompletion
end MvPowerSeries
end
