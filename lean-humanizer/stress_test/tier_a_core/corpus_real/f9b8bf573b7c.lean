import Std.Tactic.BVDecide.Normalize.Bool

namespace Std.Tactic.BVDecide
namespace Normalize

theorem Bool.lhs_ite_same_left_p : ∀ (c t e : Bool), (t == (bif c then t else e)) = (c || (t == e)) := by
  decide

end Normalize
end Std.Tactic.BVDecide
