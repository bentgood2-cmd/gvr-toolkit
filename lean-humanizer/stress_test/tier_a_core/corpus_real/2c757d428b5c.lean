import Std.Tactic.BVDecide.Reflect

namespace Std.Tactic.BVDecide
namespace Reflect
namespace BitVec

theorem lhs_ofBool_congr (b : Bool) (e' : BitVec 1) (h : e' = BitVec.ofBool b) : e'.getLsbD 0 = b := by
  cases b <;> simp [h]

end BitVec
end Reflect
end Std.Tactic.BVDecide
