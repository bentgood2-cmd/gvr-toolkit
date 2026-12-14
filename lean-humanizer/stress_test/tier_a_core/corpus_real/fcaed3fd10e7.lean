import Std.Tactic.BVDecide.Normalize.Equal

namespace Std.Tactic.BVDecide
namespace Frontend.Normalize

theorem Bool.lhs_not_bif_eq_bif (d a b c : Bool) :
    ((!(bif d then a else b)) == (bif d then a else c)) = (!d && (!b) == c) := by
  decide +revert

end Frontend.Normalize
end Std.Tactic.BVDecide
