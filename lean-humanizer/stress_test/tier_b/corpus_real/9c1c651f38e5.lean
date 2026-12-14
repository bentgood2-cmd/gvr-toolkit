import Mathlib.Order.SuccPred.CompleteLinearOrder

open Order Set
variable {ι : Sort*} {α : Type*}
section ConditionallyCompleteLattice
variable [ConditionallyCompleteLattice α] {x : α}
end ConditionallyCompleteLattice
section ConditionallyCompleteLinearOrder
variable [ConditionallyCompleteLinearOrder α] [Nonempty ι] {f : ι → α} {s : Set α} {x : α}
end ConditionallyCompleteLinearOrder
section ConditionallyCompleteLinearOrderBot
variable [ConditionallyCompleteLinearOrderBot α] {f : ι → α} {s : Set α} {x : α}

theorem lhs_iSup_Iio_eq_self_iff_isSuccPrelimit : ⨆ a : Iio x, a.1 = x ↔ IsSuccPrelimit x := by
  rw [← sSup_eq_iSup', sSup_Iio_eq_self_iff_isSuccPrelimit]

end ConditionallyCompleteLinearOrderBot
