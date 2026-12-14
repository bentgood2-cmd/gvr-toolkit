import Mathlib.Algebra.Order.Interval.Set.SuccPred

open Order
variable {α : Type*}
namespace Set
variable [LinearOrder α] [One α]
section SuccAddOrder
variable [Add α] [SuccAddOrder α] {a b : α}

theorem lhs_insert_Ico_add_one_left_eq_Ico (h : a < b) : insert a (Ico (a + 1) b) = Ico a b := by
  simpa [succ_eq_add_one] using insert_Ico_succ_left_eq_Ico h

end SuccAddOrder
end Set
