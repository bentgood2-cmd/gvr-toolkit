import Mathlib.Tactic.ComputeAsymptotics.Multiseries.Monomial.Basic

namespace Tactic.ComputeAsymptotics
open Asymptotics Filter Real
open scoped Topology
namespace UnitMonomial

theorem lhs_zeros_append_toFun {m : UnitMonomial} {left right : Basis} :
    (List.replicate left.length 0 ++ m : UnitMonomial).toFun (left ++ right) = m.toFun right := by
  induction left with
  | nil => rfl
  | cons left_hd left_tl ih => simp [List.replicate_succ, ih]

end UnitMonomial
end Tactic.ComputeAsymptotics
