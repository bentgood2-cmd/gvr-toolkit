import Mathlib.Order.Interval.Set.Basic

open Function
open OrderDual (toDual ofDual)
variable {α : Type*}
namespace Set
section Preorder
variable [Preorder α] {a a₁ a₂ b b₁ b₂ c x : α}
section matched_intervals
end matched_intervals
end Preorder
section PartialOrder
variable [PartialOrder α] {a b c : α}

theorem lhs_Iic_sdiff_Iio_same : Iic a \ Iio a = {a} := by
  rw [← Iic_sdiff_right, sdiff_sdiff_cancel_left (singleton_subset_iff.2 self_mem_Iic)]

end PartialOrder
end Set
