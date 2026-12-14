import Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Impl.Substructure

namespace Std.Tactic.BVDecide
open Std.Sat Std.Sat.AIG
namespace BVLogicalExpr
namespace bitblastWithCache

theorem lhs_go_decl_eq (idx) (aig : AIG BVBit) (cache : BVExpr.Cache aig) (h : idx < aig.decls.size) (hbounds) :
    (go aig expr cache).result.val.aig.decls[idx]'hbounds = aig.decls[idx] := by
  induction expr generalizing aig with
  | const => simp [go]
  | literal =>
    simp only [go]
    rw [BVPred.bitblast_decl_eq]
  | not expr ih =>
    simp only [go]
    have := go_le_size aig expr cache
    specialize ih aig cache (by omega) (by omega)
    rw [AIG.LawfulOperator.decl_eq (f := mkNotCached)]
    assumption
  | ite discr lhs rhs dih lih rih =>
    simp only [go]
    rw [AIG.LawfulOperator.decl_eq (f := mkIfCached), rih, lih, dih]
    · apply go_lt_size_of_lt_aig_size
      assumption
    · apply go_lt_size_of_lt_aig_size
      apply go_lt_size_of_lt_aig_size
      assumption
    · apply go_lt_size_of_lt_aig_size
      apply go_lt_size_of_lt_aig_size
      apply go_lt_size_of_lt_aig_size
      assumption
  | gate g lhs rhs lih rih =>
    cases g with
    | and =>
      simp only [go]
      rw [AIG.LawfulOperator.decl_eq (f := mkAndCached), rih, lih]
      · apply go_lt_size_of_lt_aig_size
        assumption
      · apply go_lt_size_of_lt_aig_size
        apply go_lt_size_of_lt_aig_size
        assumption
    | xor =>
      simp only [go]
      rw [AIG.LawfulOperator.decl_eq (f := mkXorCached), rih, lih]
      · apply go_lt_size_of_lt_aig_size
        assumption
      · apply go_lt_size_of_lt_aig_size
        apply go_lt_size_of_lt_aig_size
        assumption
    | beq =>
      simp only [go]
      rw [AIG.LawfulOperator.decl_eq (f := mkBEqCached), rih, lih]
      · apply go_lt_size_of_lt_aig_size
        assumption
      · apply go_lt_size_of_lt_aig_size
        apply go_lt_size_of_lt_aig_size
        assumption
    | or =>
      simp only [go]
      rw [AIG.LawfulOperator.decl_eq (f := mkOrCached), rih, lih]
      · apply go_lt_size_of_lt_aig_size
        assumption
      · apply go_lt_size_of_lt_aig_size
        apply go_lt_size_of_lt_aig_size
        assumption

end bitblastWithCache
end BVLogicalExpr
end Std.Tactic.BVDecide
