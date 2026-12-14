import Std.Tactic.BVDecide.Normalize.Bool

namespace Std.Tactic.BVDecide
namespace Normalize

theorem BitVec.lhs_ite_not_ite_right_p_p (c0 c1 : Bool) {a b : BitVec w} :
    (bif c0 then a else ~~~(bif c1 then b else ~~~a )) = (bif !c0 && c1 then ~~~b else a) := by
  cases c0 <;> cases c1 <;> simp

end Normalize
end Std.Tactic.BVDecide
