import Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas.Operations.Add

namespace Std.Tactic.BVDecide
open Std.Sat
open Std.Sat.AIG
namespace BVExpr
namespace bitblast
variable [Hashable α] [DecidableEq α]
namespace blastAdd

theorem lhs_denote_mkFullAdderCarry (assign : α → Bool) (aig : AIG α) (input : FullAdderInput aig) :
    ⟦mkFullAdderCarry aig input, assign⟧
      =
      ((⟦aig, input.lhs, assign⟧ ^^ ⟦aig, input.rhs, assign⟧) && ⟦aig, input.cin, assign⟧ ||
       ⟦aig, input.lhs, assign⟧ && ⟦aig, input.rhs, assign⟧)
    := by
  simp only [mkFullAdderCarry, Ref.cast_eq, denote_mkOrCached,
    LawfulOperator.denote_input_entry, denote_mkAndCached,
    denote_mkXorCached, denote_projected_entry]
  congr 2
  · rw [LawfulOperator.denote_mem_prefix (f := mkXorCached) (h := input.cin.hgate)]
  · rw [LawfulOperator.denote_mem_prefix
        (f := mkAndCached)
        (h := by
          apply LawfulOperator.lt_size_of_lt_aig_size (f := mkXorCached)
          apply Ref.hgate),
      LawfulOperator.denote_mem_prefix (f := mkXorCached) (h := input.lhs.hgate)]
  · rw [
      LawfulOperator.denote_mem_prefix
        (f := mkAndCached)
        (h := by
          apply LawfulOperator.lt_size_of_lt_aig_size (f := mkXorCached)
          apply Ref.hgate),
      LawfulOperator.denote_mem_prefix (f := mkXorCached) (h := input.rhs.hgate)]

end blastAdd
end bitblast
end BVExpr
end Std.Tactic.BVDecide
