import Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Expr

namespace Std.Tactic.BVDecide
open Std.Sat
open Std.Sat.AIG
namespace BVExpr
namespace Cache

theorem lhs_Inv_empty (aig : AIG BVBit) : Inv assign aig Cache.empty := by
  intro k hk
  simp [Cache.empty] at hk

end Cache
end BVExpr
end Std.Tactic.BVDecide
