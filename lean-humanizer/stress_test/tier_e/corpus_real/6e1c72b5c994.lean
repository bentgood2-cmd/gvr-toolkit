import Mathlib.SetTheory.Ordinal.Family

open Function Cardinal Set Order
universe u v w
namespace Ordinal
variable {α β : Type*}

theorem lhs_lift_card_sInf_compl_le (s : Set Ordinal.{u}) :
    Cardinal.lift.{u + 1} (sInf sᶜ).card ≤ #s := by
  rw [← cardinalMk_Iio]
  refine mk_le_mk_of_subset fun x (hx : x < _) ↦ ?_
  rw [← not_notMem]
  exact notMem_of_lt_csInf' hx

end Ordinal
