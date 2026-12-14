import Mathlib.Computability.TuringMachine.ToPartrec

open List (Vector)
open Function (update)
open Relation StateTransition
namespace Turing
namespace PartrecToTM2
section
open ToPartrec
open K'
open TM2.Stmt

theorem lhs_codeSupp_case (f g k) :
    codeSupp (Code.case f g) k =
      trStmts₁ (trNormal (Code.case f g) k) ∪ (codeSupp f k ∪ codeSupp g k) := by
  simp [codeSupp, codeSupp', Finset.union_assoc, Finset.union_left_comm]

end
end PartrecToTM2
end Turing
