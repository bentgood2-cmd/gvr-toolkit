import Init.Data.String.Lemmas.FindPos

namespace String
namespace Slice

theorem lhs_offset_posLE_le {s : Slice} {p : Pos.Raw} : (s.posLE p).offset ≤ p := by
  fun_induction posLE with
  | case1 => simp
  | case2 => exact Std.le_trans ‹_› (Std.le_of_lt (Pos.Raw.dec_lt ‹_›))

end Slice
end String
