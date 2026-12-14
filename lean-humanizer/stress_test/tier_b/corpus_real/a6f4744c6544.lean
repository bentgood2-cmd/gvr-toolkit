import Mathlib.Algebra.Order.Interval.Finset.SuccPred

open Order
variable {α : Type*}
namespace Finset
variable [LinearOrder α] [One α]
section LocallyFiniteOrder
variable [LocallyFiniteOrder α]
section SuccAddOrder
variable [Add α] [SuccAddOrder α] {a b : α}
variable [NoMaxOrder α]
end SuccAddOrder
section PredSubOrder
variable [Sub α] [PredSubOrder α] {a b : α}

theorem lhs_Icc_sub_one_right_eq_Ico_of_not_isMin (hb : ¬ IsMin b) (a : α) : Icc a (b - 1) = Ico a b := by
  simpa [pred_eq_sub_one] using Icc_pred_right_eq_Ico_of_not_isMin hb a

end PredSubOrder
end LocallyFiniteOrder
end Finset
