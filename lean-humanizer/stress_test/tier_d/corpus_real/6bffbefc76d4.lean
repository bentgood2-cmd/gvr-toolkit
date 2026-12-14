import Mathlib.Order.Interval.Set.WithBotTop

open Set
variable {α : Type*}
namespace WithTop
variable [Preorder α] {a b : α}

theorem lhs_image_coe_Ico : (some : α → WithTop α) '' Ico a b = Ico (a : WithTop α) b := by
  rw [← preimage_coe_Ico, image_preimage_eq_inter_range, range_coe,
    inter_eq_self_of_subset_left (Subset.trans Ico_subset_Iio_self <| Iio_subset_Iio le_top)]

end WithTop
