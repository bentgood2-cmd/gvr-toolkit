import Std.Tactic.BVDecide.Reflect

namespace Std.Tactic.BVDecide
namespace Reflect
namespace BitVec
end BitVec
namespace Bool
end Bool
open Std.Sat

theorem lhs_verifyCert_correct : ∀ cnf cert, verifyCert cnf cert = true → cnf.Unsat := by
  intro c b h1
  unfold verifyCert at h1
  split at h1
  . apply LRAT.check_sound
    assumption
  . contradiction

end Reflect
end Std.Tactic.BVDecide
