import Mathlib.NumberTheory.NumberField.InfinitePlace.Basic

open scoped Finset Topology
namespace NumberField
open Fintype Module
variable (K : Type*) [Field K]
variable {K}
namespace InfinitePlace
variable [NumberField K]
variable (K)
variable {K}

theorem lhs_nrRealPlaces_pos_of_odd_finrank (h : Odd (finrank ℚ K)) :
    0 < nrRealPlaces K := by
  refine Nat.pos_of_ne_zero ?_
  by_contra hc
  refine (Nat.not_odd_iff_even.mpr ?_) h
  rw [← card_add_two_mul_card_eq_rank, hc, zero_add]
  exact even_two_mul (nrComplexPlaces K)

end InfinitePlace
end NumberField
