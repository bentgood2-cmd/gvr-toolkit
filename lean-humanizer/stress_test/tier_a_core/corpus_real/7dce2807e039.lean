import Std.Tactic.BVDecide.Reflect

namespace Std.Tactic.BVDecide
namespace Reflect
namespace BitVec
end BitVec
namespace Bool

theorem lhs_not_congr (x x' : Bool) (h : x' = x) : (!x') = (!x) := by
  simp[*]

end Bool
end Reflect
end Std.Tactic.BVDecide
