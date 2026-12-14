import Mathlib.Data.Multiset.FinsetOps

namespace Multiset
open List
variable {α : Type*} [DecidableEq α] {s : Multiset α}

theorem Subset.lhs_ndinter_eq_left {s t : Multiset α} (h : s ⊆ t) : s.ndinter t = s := by
  induction s, t using Quot.induction_on₂
  rw [quot_mk_to_coe'', quot_mk_to_coe'', coe_ndinter, List.Subset.inter_eq_left h]

end Multiset
