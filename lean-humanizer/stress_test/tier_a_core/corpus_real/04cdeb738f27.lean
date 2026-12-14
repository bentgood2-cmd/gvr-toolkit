import Std.Tactic.BVDecide.Reflect

namespace Std.Tactic.BVDecide
namespace Reflect
namespace BitVec

theorem lhs_cond_false (discr : Bool) (lhs rhs : BitVec w) :
    (discr || ((bif discr then lhs else rhs) == rhs)) = true := by
  cases discr <;> simp

end BitVec
end Reflect
end Std.Tactic.BVDecide
