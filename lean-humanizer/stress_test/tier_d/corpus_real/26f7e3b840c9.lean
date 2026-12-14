import Mathlib.Analysis.Complex.ExponentialBounds

set_option doc.verso true
set_option doc.verso.suggestions false
namespace Real
open IsAbsoluteValue Finset CauSeq Complex

theorem lhs_exp_neg_one_gt_d9 : 0.36787944116 < exp (-1) := by
  rw [exp_neg, lt_inv_comm₀ _ (exp_pos _)]
  · refine lt_of_le_of_lt (sub_le_iff_le_add.1 (abs_sub_le_iff.1 exp_one_near_10).1) ?_
    norm_num
  · norm_num

end Real
