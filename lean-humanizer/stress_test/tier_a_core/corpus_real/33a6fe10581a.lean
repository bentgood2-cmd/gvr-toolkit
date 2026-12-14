import Std.Data.String.ToInt

namespace String
namespace Slice

theorem lhs_isInt_of_toInt_q_eq_some {s : String.Slice} (h : s.toInt? = some a) : s.isInt = true := by
  simp [← isSome_toInt?, h]

end Slice
end String
