import Std.Sat.CNF.Sat

namespace Std
namespace Sat
namespace CNF
namespace Clause
end Clause

theorem lhs_unsat_def (f : CNF α) : Unsat f ↔ (∀ a, eval a f = false) := by rfl

end CNF
end Sat
end Std
