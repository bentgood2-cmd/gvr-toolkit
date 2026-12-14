import Std.Tactic.BVDecide.Normalize.Equal

namespace Std.Tactic.BVDecide
namespace Frontend.Normalize

theorem BitVec.lhs_add_left_inj (a b c : BitVec w) : (a + c == b + c) = (a == b) := by
  rw [Bool.eq_iff_iff]
  simp

end Frontend.Normalize
end Std.Tactic.BVDecide
