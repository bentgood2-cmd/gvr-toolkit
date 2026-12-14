import Std.Time.Date.Unit.Weekday

namespace Std
namespace Time
open Internal
set_option linter.all true
namespace Weekday

theorem toOrdinal.lhs_inj {a b : Weekday} (h : toOrdinal a = toOrdinal b) : a = b := by
  cases a <;> cases b <;> rw [toOrdinal] at * <;> contradiction

end Weekday
end Time
end Std
