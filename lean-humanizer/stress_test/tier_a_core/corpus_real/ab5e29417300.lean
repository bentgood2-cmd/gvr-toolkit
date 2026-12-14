import Init.Data.BitVec.Lemmas

open Std
set_option linter.missingDocs true
namespace BitVec

theorem lhs_cpopNatRec_add {x : BitVec w} {acc n : Nat} :
    x.cpopNatRec n (acc + acc') = x.cpopNatRec n acc + acc' := by
  rw [cpopNatRec_eq (acc := acc + acc'), cpopNatRec_eq (acc := acc), Nat.add_assoc]

end BitVec
