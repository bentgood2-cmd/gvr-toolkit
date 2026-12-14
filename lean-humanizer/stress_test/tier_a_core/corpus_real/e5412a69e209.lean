import Std.Tactic.BVDecide.Bitblast.BVExpr.Basic

namespace Std.Tactic.BVDecide
namespace BVBinOp
end BVBinOp
namespace BVUnOp
end BVUnOp
namespace BVExpr

theorem lhs_eval_shiftLeft : eval assign (.shiftLeft lhs rhs) = (eval assign lhs) <<< (eval assign rhs) := by
  rfl

end BVExpr
end Std.Tactic.BVDecide
