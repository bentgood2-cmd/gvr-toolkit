import Std.Data.String.ToInt

namespace String
namespace Slice
end Slice
end String

theorem Nat.lhs_isInt_repr (n : Nat) : n.repr.isInt = true := by
  simp [← String.isSome_toInt?]

