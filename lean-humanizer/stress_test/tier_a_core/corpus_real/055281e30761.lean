import Std.Tactic.BVDecide.Normalize.Bool

namespace Std.Tactic.BVDecide
namespace Normalize

theorem Bool.lhs_ite_ite_right_p (c0 c1 : Bool) {a b : α} :
    (bif c0 then a else (bif c1 then a else b)) = (bif !c0 && !c1 then b else a) := by
  cases c0 <;> cases c1 <;> simp

end Normalize
end Std.Tactic.BVDecide
