import Std.Tactic.BVDecide.Bitblast.BVExpr.Basic

namespace Std.Tactic.BVDecide
namespace BVBinOp
end BVBinOp
namespace BVUnOp
end BVUnOp
namespace BVExpr

theorem lhs_eval_var : eval assign ((.var idx) : BVExpr w) = (assign.get idx).bv.truncate w := by
  rw [eval]
  split
  next h =>
    subst h
    simp
  · rfl

end BVExpr
end Std.Tactic.BVDecide
