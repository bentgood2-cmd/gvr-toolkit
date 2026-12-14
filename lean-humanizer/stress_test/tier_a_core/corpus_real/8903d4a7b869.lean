import Std.Tactic.BVDecide.LRAT.Internal.Assignment

namespace Std.Tactic.BVDecide.LRAT.Internal
open Std.Sat Std.Do
namespace AssignValue
end AssignValue
namespace Assignment

theorem lhs_get_eq_true_iff {a : Assignment} :
    a.get atom = .true ↔ a.get? atom = some true := by
  rw [get?]
  cases a.get atom <;> simp [AssignValue.toOption]

end Assignment
end Std.Tactic.BVDecide.LRAT.Internal
