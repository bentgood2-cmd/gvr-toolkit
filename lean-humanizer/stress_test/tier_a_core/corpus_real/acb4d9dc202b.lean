import Std.Tactic.BVDecide.Normalize.BitVec

namespace Std.Tactic.BVDecide
namespace Normalize
section Reduce
end Reduce
section Constant
end Constant

theorem BitVec.lhs_norm_bv_add_mul_p {x y : BitVec w} : ~~~(~~~y * x) + 1#w = x + (y * x) := by
  rw [BitVec.mul_comm (~~~y) x, BitVec.mul_comm y x, BitVec.norm_bv_add_mul]

end Normalize
end Std.Tactic.BVDecide
